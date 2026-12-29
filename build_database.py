"""Step 1: build the database (complete Quran, complete Bible, commentaries).

Run:  python build_database.py

It downloads the texts, saves them in scripture.db, then prepares the search
with Ollama (model bge-m3). If it stops, run it again: it continues.

The program never writes, corrects or completes a text. It only copies what the
sources send. Missing texts are listed in database_report.txt.
"""
import json
import os
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

SERVER = "http://localhost:11434"
SEARCH_MODEL = "bge-m3"
DB = "scripture.db"
CACHE = "downloads"
SIZE, STEP = 4, 3           # a passage has 4 verses; the next starts 3 later

QURAN = [("ar", "quran-simple", "Quran, simple Arabic text"),
         ("en", "en.pickthall", "Quran, Pickthall translation")]
BIBLE = [("ar", "arabicsv", "Bible, Smith and Van Dyke (Arabic)"),
         ("en", "web", "World English Bible")]
TAFSIR = [("ar", "ar-tafsir-ibn-kathir", "ابن كثير"),
          ("ar", "ar-tafsir-al-tabari", "الطبري"),
          ("ar", "ar-tafseer-al-saddi", "السعدي"),
          ("en", "en-tafisr-ibn-kathir", "Ibn Kathir (shortened English)"),
          ("en", "en-al-jalalayn", "Al-Jalalayn")]
# These Bible commentaries exist in English only at this source.
BIBLE_COMMENTARY = [("matthew-henry", "Matthew Henry"),
                    ("john-gill", "John Gill"),
                    ("jamieson-fausset-brown", "Jamieson, Fausset and Brown")]
URL_QURAN = "https://api.alquran.cloud/v1/quran/"
URL_BIBLE = "https://api.getbible.net/v2/"
URL_TAFSIR = "https://raw.githubusercontent.com/spa5k/tafsir_api/main/tafsir/"
URL_COMMENTARY = "https://bible.helloao.org/api/c/"

BOOKS = """GEN Genesis|EXO Exodus|LEV Leviticus|NUM Numbers|DEU Deuteronomy
JOS Joshua|JDG Judges|RUT Ruth|1SA 1 Samuel|2SA 2 Samuel|1KI 1 Kings|2KI 2 Kings
1CH 1 Chronicles|2CH 2 Chronicles|EZR Ezra|NEH Nehemiah|EST Esther|JOB Job
PSA Psalms|PRO Proverbs|ECC Ecclesiastes|SNG Song of Solomon|ISA Isaiah
JER Jeremiah|LAM Lamentations|EZK Ezekiel|DAN Daniel|HOS Hosea|JOL Joel|AMO Amos
OBA Obadiah|JON Jonah|MIC Micah|NAM Nahum|HAB Habakkuk|ZEP Zephaniah|HAG Haggai
ZEC Zechariah|MAL Malachi|MAT Matthew|MRK Mark|LUK Luke|JHN John|ACT Acts
ROM Romans|1CO 1 Corinthians|2CO 2 Corinthians|GAL Galatians|EPH Ephesians
PHP Philippians|COL Colossians|1TH 1 Thessalonians|2TH 2 Thessalonians
1TI 1 Timothy|2TI 2 Timothy|TIT Titus|PHM Philemon|HEB Hebrews|JAS James
1PE 1 Peter|2PE 2 Peter|1JN 1 John|2JN 2 John|3JN 3 John|JUD Jude|REV Revelation"""
BOOKS = [b.strip().split(" ", 1) for b in re.split(r"[|\n]", BOOKS)]


def fetch(url, name):
    """Download once, keep a copy in the downloads folder. None = not there."""
    path = os.path.join(CACHE, name)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    error = None
    for attempt in range(4):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=300) as reply:
                data = json.loads(reply.read().decode("utf-8-sig"))
            with open(path + ".part", "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
            os.replace(path + ".part", path)
            return data
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            error = e
        except Exception as e:
            error = e
        time.sleep(3 * (attempt + 1))
    sys.exit(f"\nCould not download {url}\n{error}\n"
             "Check the internet, then run this program again. It continues.")


def plain(text):
    """Text without vowel marks. Used only to search and compare."""
    text = re.sub("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]", "", text)
    text = re.sub("[إأآٱ]", "ا", text).replace("ى", "ي").replace("ة", "ه")
    return " ".join(re.sub(r"[^\w\s]", " ", text.lower()).split())


def stem(word):
    """Remove a joined Arabic beginning such as و، ال، ب (search only)."""
    for start in ("وال", "بال", "فال", "كال", "لل", "ال", "و", "ف", "ب", "ل"):
        if word.startswith(start) and len(word) - len(start) >= 3:
            return word[len(start):]
    return word


def search_words(text):
    return " ".join(stem(w) for w in plain(text).split())


def tidy(text):
    return " ".join(text.split())       # only joins lines and double spaces


def flat(item):
    """All the text inside a commentary item, in order."""
    if isinstance(item, str):
        return item
    if isinstance(item, list):
        return "\n".join(t for t in map(flat, item) if t.strip())
    if isinstance(item, dict):
        return flat(item.get("text") or item.get("content") or "")
    return ""


def save_quran(db, report):
    for lang, code, title in QURAN:
        data = fetch(URL_QURAN + code, f"quran_{code}.json")["data"]
        rows = [("quran", lang, 1, s["number"], a["numberInSurah"], tidy(a["text"]))
                for s in data["surahs"] for a in s["ayahs"] if a["text"].strip()]
        if len(rows) != 6236:
            sys.exit(f"{title}: {len(rows)} verses came, not 6236. Nothing was saved.")
        db.executemany("INSERT INTO verses VALUES (?,?,?,?,?,?)", rows)
        if lang == "ar":
            db.executemany("INSERT INTO names VALUES ('quran',?,?,?)",
                           [(s["number"], s["englishName"], tidy(s["name"]))
                            for s in data["surahs"]])
        source(db, report, title, URL_QURAN + code, len(rows), "verses", "")


def save_bible(db, report):
    refs = {}
    for lang, code, title in BIBLE:
        data = fetch(URL_BIBLE + code + ".json", f"bible_{code}.json")
        rows, names, empty = [], [], 0
        for b in data["books"]:
            if not 1 <= int(b["nr"]) <= 66:
                continue
            names.append((int(b["nr"]), b["name"]))
            for c in b["chapters"]:
                for v in c["verses"]:
                    if v["text"].strip():
                        rows.append(("bible", lang, int(b["nr"]), int(c["chapter"]),
                                     int(v["verse"]), tidy(v["text"])))
                    else:
                        empty += 1
        if len(names) != 66 or len(rows) < 30000:
            sys.exit(f"{title}: only {len(names)} books and {len(rows)} verses "
                     "came. Nothing was saved.")
        db.executemany("INSERT INTO verses VALUES (?,?,?,?,?,?)", rows)
        refs[lang] = {r[2:5] for r in rows}
        if lang == "ar":
            db.executemany("INSERT INTO names VALUES ('bible',?,?,?)",
                           [(n, BOOKS[n - 1][1], name) for n, name in names])
        source(db, report, title, URL_BIBLE + code + ".json", len(rows), "verses",
               f"{empty} empty verses were skipped" if empty else "")
    for a, b in (("ar", "en"), ("en", "ar")):
        only = sorted(refs[a] - refs[b])
        if only:
            show = ", ".join(f"{BOOKS[n - 1][1]} {c}:{v}" for n, c, v in only[:40])
            report.append(f"  Bible verses in '{a}' but not in '{b}': {len(only)} "
                          f"({show}{' ...' if len(only) > 40 else ''})")


def save_tafsir(db, report):
    for lang, code, author in TAFSIR:
        print(f"  {author}", flush=True)
        with ThreadPoolExecutor(6) as pool:
            files = list(pool.map(lambda n: fetch(f"{URL_TAFSIR}{code}/{n}.json",
                                                  f"tafsir_{code}_{n}.json"),
                                  range(1, 115)))
        rows, seen = {}, set()
        for surah, data in enumerate(files, 1):
            data = data["ayahs"] if isinstance(data, dict) else data or []
            for a in data:
                if a["text"].strip():
                    seen.add((surah, a["ayah"]))
                    # one explanation can cover several verses: keep it once
                    rows.setdefault((surah, a["text"].strip()), []).append(a["ayah"])
        db.executemany("INSERT INTO commentary VALUES (?,?,?,?,?,?,?,?)",
                       [("quran", lang, author, 1, s, min(v), max(v), t)
                        for (s, t), v in rows.items()])
        source(db, report, "Tafsir: " + author, URL_TAFSIR + code, len(rows),
               "explanations", f"{6236 - len(seen)} verses have no text from this source")


def save_bible_commentary(db, report):
    number = {code: i for i, (code, _) in enumerate(BOOKS, 1)}
    chapters = {}
    for b, c in db.execute("SELECT book, MAX(chapter) FROM verses WHERE scripture='bible'"
                           " GROUP BY book"):
        chapters[b] = c
    for code, author in BIBLE_COMMENTARY:
        print(f"  {author}", flush=True)
        whole = fetch(f"{URL_COMMENTARY}{code}/complete.json", f"commentary_{code}.json")
        parts = []
        if whole:
            for b in whole["books"]:
                parts += [(b["id"], c.get("chapter", c)) for c in b["chapters"]]
        else:           # no single file: take it chapter by chapter
            todo = [(BOOKS[b - 1][0], c) for b in chapters for c in range(1, chapters[b] + 1)]
            with ThreadPoolExecutor(6) as pool:
                got = pool.map(lambda t: fetch(f"{URL_COMMENTARY}{code}/{t[0]}/{t[1]}.json",
                                               f"commentary_{code}_{t[0]}_{t[1]}.json"), todo)
                parts = [(t[0], g["chapter"]) for t, g in zip(todo, got) if g]
        rows = []
        for book, chapter in parts:
            if book not in number:
                continue
            items = [(int(i["number"]), flat(i.get("content")).strip())
                     for i in chapter["content"] if isinstance(i, dict) and "number" in i]
            items = sorted(i for i in items if i[1])
            for k, (verse, text) in enumerate(items):
                # an explanation goes on until the next one begins
                last = items[k + 1][0] - 1 if k + 1 < len(items) else 999
                rows.append(("bible", "en", author, number[book], int(chapter["number"]),
                             verse, max(verse, last), text))
        db.executemany("INSERT INTO commentary VALUES (?,?,?,?,?,?,?,?)", rows)
        source(db, report, "Bible commentary: " + author, f"{URL_COMMENTARY}{code}",
               len(rows), "explanations",
               "" if rows else "NOTHING CAME from this source, so it is not in the database")


def source(db, report, title, url, count, kind, note):
    db.execute("INSERT INTO sources VALUES (?,?,?,?,?)", (title, url, count, kind, note))
    line = f"{title}: {count} {kind}. {note}".strip()
    report.append(line + f"\n  {url}")
    print("  " + line, flush=True)


def make_passages(db):
    chapters = {}
    for row in db.execute("SELECT rowid, scripture, lang, book, chapter, text FROM verses"
                          " ORDER BY scripture, lang, book, chapter, verse"):
        chapters.setdefault(row[1:5], []).append((row[0], row[5]))
    n = 0
    for (scripture, lang, book, _), verses in chapters.items():
        start = 0
        while True:
            part = verses[start:start + SIZE]
            text = " ".join(t for _, t in part)
            db.execute("INSERT INTO passages VALUES (?,?,?,?,?,?)",
                       (n, scripture, lang, book, json.dumps([i for i, _ in part]), plain(text)))
            db.execute("INSERT INTO words(rowid, text) VALUES (?,?)", (n, search_words(text)))
            n += 1
            if start + SIZE >= len(verses):
                break
            start += STEP


def texts():
    os.makedirs(CACHE, exist_ok=True)
    if os.path.exists(DB):
        print(f"{DB} is ready already.")
        return
    part = DB + ".part"
    if os.path.exists(part):
        os.remove(part)
    db = sqlite3.connect(part)
    db.executescript("""
        CREATE TABLE verses(scripture, lang, book INT, chapter INT, verse INT, text);
        CREATE TABLE names(scripture, number INT, en, ar);
        CREATE TABLE commentary(scripture, lang, author, book INT, chapter INT,
                                first INT, last INT, text);
        CREATE TABLE sources(title, url, count INT, kind, note);
        CREATE TABLE passages(id INTEGER PRIMARY KEY, scripture, lang, book INT, verses, text);
        CREATE VIRTUAL TABLE words USING fts5(text, tokenize='porter unicode61');""")
    report = []
    print("1/4 Quran", flush=True)
    save_quran(db, report)
    print("2/4 Bible", flush=True)
    save_bible(db, report)
    print("3/4 Commentaries. This is the longest download.", flush=True)
    save_tafsir(db, report)
    save_bible_commentary(db, report)
    make_passages(db)
    db.executescript("CREATE INDEX v ON verses(scripture, lang, book, chapter, verse);"
                     "CREATE INDEX c ON commentary(scripture, lang, book, chapter);")
    db.commit()
    db.close()
    os.replace(part, DB)
    with open("database_report.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(report) + "\n")
    print("Saved scripture.db and database_report.txt", flush=True)


def embed(items):
    request = urllib.request.Request(
        SERVER + "/api/embed",
        data=json.dumps({"model": SEARCH_MODEL, "input": items}).encode("utf-8"),
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=1800) as reply:
            return json.loads(reply.read().decode("utf-8"))["embeddings"]
    except urllib.error.HTTPError as e:
        sys.exit(f"Ollama refused: {e.read().decode('utf-8', 'replace')}")
    except (urllib.error.URLError, OSError) as e:
        sys.exit(f"\nCannot get an answer from Ollama ({e}).\n"
                 "Start it, then run this program again. It continues.")


def vectors():
    import numpy as np
    db = sqlite3.connect(DB)
    rows = [t for t, in db.execute("SELECT text FROM passages ORDER BY id")]
    if os.path.exists("vectors.npy"):
        if len(np.load("vectors.npy", mmap_mode="r")) == len(rows):
            print("The search is ready already.")
            return
        os.remove("vectors.npy")
    print(f"4/4 Preparing the search: {len(rows)} passages", flush=True)
    os.makedirs("vectors_part", exist_ok=True)
    block, started, made = 1024, time.time(), 0
    names = []
    for i in range(0, len(rows), block):
        name = f"vectors_part/{len(rows)}_{i}.npy"
        names.append(name)
        if os.path.exists(name):
            continue
        out = []
        for j in range(i, min(i + block, len(rows)), 32):
            out += embed(rows[j:min(j + 32, i + block)])
        v = np.array(out, dtype="float32")
        v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
        np.save(name + ".tmp.npy", v)
        os.replace(name + ".tmp.npy", name)
        made += len(v)
        left = (len(rows) - i - len(v)) * (time.time() - started) / made
        print(f"  {i + len(v)}/{len(rows)}   about {left / 60:.0f} minutes left", flush=True)
    np.save("vectors_tmp.npy", np.concatenate([np.load(n) for n in names]))
    os.replace("vectors_tmp.npy", "vectors.npy")
    for n in names:
        os.remove(n)
    print("The search is ready.")


if __name__ == "__main__":
    try:
        import numpy  # noqa: F401
    except ImportError:
        sys.exit("numpy is missing. Run:  pip install numpy")
    texts()
    vectors()
    print("Finished. Now run:  python chatbot.py")
