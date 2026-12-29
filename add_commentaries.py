"""Add more commentaries to scripture.db. The database is NOT built again.

Run once:  python add_commentaries.py
If it stops, run it again: it continues, and it skips what is there already.
"""
import html
import os
import re
import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor

import build_database as b

TAFSIR = [("ar", "ar-tafseer-al-qurtubi", "القرطبي"),
          ("ar", "ar-tafsir-al-baghawi", "البغوي"),
          ("ar", "ar-tafsir-muyassar", "التفسير الميسر"),
          ("ar", "ar-tafsir-al-wasit", "التفسير الوسيط"),
          ("en", "en-tafsir-maarif-ul-quran", "Maarif-ul-Quran (Muhammad Shafi)"),
          ("en", "en-tazkirul-quran", "Tazkirul Quran (Wahiduddin Khan)"),
          ("en", "en-tafsir-al-mukhtasar", "Al-Mukhtasar")]
# Looked up by name in the list of the source, because only the list has the exact ids.
BIBLE = [("clarke", "Adam Clarke"), ("keil", "Keil and Delitzsch (Old Testament)"),
         ("tyndale", "Tyndale Open Study Notes"), ("calvin", "John Calvin")]
LIST = "https://bible.helloao.org/api/available_commentaries.json"
# Barnes' Notes on the whole Bible, public domain, one file for each chapter.
# The long number is one fixed version of the source, so the text cannot change later.
BARNES = "Albert Barnes (Barnes' Notes)"
URL_BARNES = ("https://raw.githubusercontent.com/DK7602/Scripture-Study/"
              "42edb03b8f3fad7e8f0de33454ec591d3b99688e/public/data/comm/barnes/")
SAADI = "السعدي"
SAADI_2 = "ar-tafsir-as-saadi"      # a second file of the same tafsir, at the same source


def without_tags(text):
    """Only the web page tags are removed. The words are not changed."""
    text = re.sub(r"</p>|<br\s*/?>", "\n", text)
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    lines = (" ".join(line.split()) for line in text.split("\n"))
    return "\n".join(line for line in lines if line)


def save_barnes(db, report):
    print(f"  {BARNES}: 1189 chapters", flush=True)
    todo = db.execute("SELECT DISTINCT book, chapter FROM verses WHERE scripture='bible' "
                      "AND lang='en' ORDER BY book, chapter").fetchall()

    def get(item):
        code = b.BOOKS[item[0] - 1][0]
        return b.fetch(f"{URL_BARNES}{code}/{item[1]}.json",
                       f"barnes_{code}_{item[1]}.json")
    with ThreadPoolExecutor(6) as pool:
        files = list(pool.map(get, todo))
    rows = [("bible", "en", BARNES, book, chapter, first, last, without_tags(text))
            for (book, chapter), data in zip(todo, files) if data
            for first, last, text in data["e"]]
    rows = [r for r in rows if r[7]]
    db.executemany("INSERT INTO commentary VALUES (?,?,?,?,?,?,?,?)", rows)
    b.source(db, report, "Bible commentary: " + BARNES, URL_BARNES, len(rows), "explanations",
             f"{sum(f is None for f in files)} chapters have no file at this source")


def complete_saadi(db, report):
    """Add al-Saadi only for the verses where the first file has no text."""
    title = "Tafsir: " + SAADI + " (missing verses)"
    if db.execute("SELECT 1 FROM sources WHERE title=?", (title,)).fetchone():
        print(f"  {title}: here already")
        return
    there = set()
    for surah, first, last in db.execute(
            "SELECT chapter, first, last FROM commentary WHERE author=?", (SAADI,)):
        there.update((surah, v) for v in range(first, last + 1))
    missing = [v for v in db.execute("SELECT chapter, verse FROM verses WHERE scripture="
                                     "'quran' AND lang='ar' ORDER BY chapter, verse")
               if v not in there]
    rows = []
    for surah in sorted({s for s, _ in missing}):
        data = b.fetch(f"{b.URL_TAFSIR}{SAADI_2}/{surah}.json", f"tafsir_{SAADI_2}_{surah}.json")
        data = data["ayahs"] if isinstance(data, dict) else data or []
        texts = {a["ayah"]: a["text"].strip() for a in data}
        for s, verse in missing:
            text = texts.get(verse, "") if s == surah else ""
            if not text:
                continue
            if rows and rows[-1][4] == surah and rows[-1][6] == verse - 1 and rows[-1][7] == text:
                rows[-1][6] = verse         # the same text explains the next verse too
            else:
                rows.append(["quran", "ar", SAADI, 1, surah, verse, verse, text])
    db.executemany("INSERT INTO commentary VALUES (?,?,?,?,?,?,?,?)", rows)
    left = len(missing) - sum(r[6] - r[5] + 1 for r in rows)
    b.source(db, report, title, b.URL_TAFSIR + SAADI_2, len(rows), "explanations",
             f"{len(missing)} verses had no text; now {left}")


def main():
    if not os.path.exists(b.DB):
        sys.exit(f"{b.DB} is not in this folder. Run this program in the project folder.")
    os.makedirs(b.CACHE, exist_ok=True)
    db = sqlite3.connect(b.DB)
    there = {a for a, in db.execute("SELECT DISTINCT author FROM commentary")}
    report = []
    for item in TAFSIR:
        if item[2] in there:
            print(f"  {item[2]}: here already")
            continue
        b.TAFSIR = [item]
        b.save_tafsir(db, report)
        db.commit()
    complete_saadi(db, report)
    db.commit()
    if BARNES in there:
        print(f"  {BARNES}: here already")
    else:
        save_barnes(db, report)
        db.commit()
    listed = (b.fetch(LIST, "commentary_list.json") or {}).get("commentaries", [])
    for word, author in BIBLE:
        if author in there:
            print(f"  {author}: here already")
            continue
        code = next((c["id"] for c in listed if word in
                     f"{c['id']} {c.get('name', '')} {c.get('englishName', '')}".lower()), None)
        if code is None:
            print(f"  {author}: the source does not have it, so it was not added")
            report.append(f"{author}: the source does not have it")
            continue
        b.BIBLE_COMMENTARY = [(code, author)]
        b.save_bible_commentary(db, report)
        db.commit()
    db.execute("CREATE INDEX IF NOT EXISTS c ON commentary(scripture, lang, book, chapter)")
    db.commit()
    if report:
        with open("database_report.txt", "a", encoding="utf-8") as f:
            f.write("\n".join(report) + "\n")
    total = db.execute("SELECT COUNT(DISTINCT author), COUNT(*) FROM commentary").fetchone()
    print(f"Finished. The database now has {total[0]} commentaries and {total[1]} texts.")


if __name__ == "__main__":
    main()
