"""PART 2: THE SEARCH. It finds the verses for a question. It does not write any answer."""
import json
import os
import re
import sqlite3
import sys
import threading
import urllib.error
import urllib.request

import numpy as np

from build_database import DB, SEARCH_MODEL, SERVER, plain, search_words, stem

OPTIONS = {"temperature": 0, "seed": 42, "num_predict": 300, "num_ctx": 8192}
PASSAGES = 5            # passages of 4 verses given to the model
CANDIDATES = 50         # passages that the reranker reads before it keeps the best
STORY = 1 / 60          # extra points for passages in the story of a named prophet
METHODS = ("normal", "rerank", "combined", "languages", "rewrites", "commentary", "all")
REWRITER = "qwen2.5:7b"     # writes the other questions, the same for every model
REWRITE = {
    "ar": ("اكتب ثلاث صيغ أخرى للسؤال التالي باللغة العربية للبحث في النصوص. استعمل كلمات "
           "مختلفة قريبة من لغة الكتاب، واحتفظ بأسماء الأشخاص واسم الكتاب. لا تجب عن السؤال."),
    "en": ("Write three other versions of the question below, in English, for searching in "
           "the texts. Use different words that are close to the language of scripture. Keep "
           "the names of the people and of the book. Do not answer the question."),
}
# name shown, name in the Pickthall Quran, names in the English Bible (empty = not
# searched), and other spellings. The first Arabic spelling is used to find the
# prophet in the Arabic Quran.
PROPHETS = [
    ("Adam / آدم", "Adam", "Adam", "ادم"), ("Idris / إدريس", "Idris", "", "ادريس"),
    ("Noah / نوح", "Noah", "Noah", "nuh نوح"), ("Hud / هود", "Hud", "", "هود"),
    ("Salih / صالح", "Salih", "", "saleh صالح"),
    ("Abraham / إبراهيم", "Abraham", "Abraham Abram", "ibrahim ابراهيم"),
    ("Lot / لوط", "Lot", "Lot", "lut لوط"),
    ("Ishmael / إسماعيل", "Ishmael", "Ishmael", "ismail اسماعيل"),
    ("Isaac / إسحاق", "Isaac", "Isaac", "ishaq اسحاق"),
    ("Jacob / يعقوب", "Jacob", "Jacob", "yaqub يعقوب"),
    ("Joseph / يوسف", "Joseph", "Joseph", "yusuf yousuf يوسف"),
    ("Shu'ayb / شعيب", "Shu'eyb", "", "shuayb shuaib شعيب"),
    ("Job / أيوب", "Job", "Job", "ayyub ايوب"),
    ("Dhul-Kifl / ذو الكفل", "Dhu'l-Kifl", "", "الكفل"),
    ("Moses / موسى", "Moses", "Moses", "musa موسي"),
    ("Aaron / هارون", "Aaron", "Aaron", "harun هارون"),
    ("David / داود", "David", "David", "dawud داوود داود"),
    ("Solomon / سليمان", "Solomon", "Solomon", "sulayman suleiman سليمان"),
    ("Elijah / إلياس", "Elias", "Elijah", "ilyas الياس ايليا"),
    ("Elisha / اليسع", "Elisha", "Elisha", "اليسع اليشع"),
    ("Jonah / يونس", "Jonah", "Jonah", "yunus يونس يونان"),
    ("Zechariah / زكريا", "Zachariah", "Zacharias Zechariah", "zakariya زكريا زكرياء"),
    ("John / يحيى", "John", "John", "yahya يحيي يوحنا"),
    ("Jesus / عيسى", "Jesus", "Jesus", "isa عيسي يسوع"),
    ("Muhammad / محمد", "Muhammad", "", "mohammed محمد")]
STOP = set(plain("""في من ما ماذا هل على الى عن كم كيف لماذا اين متى هو هي هذا هذه الذي التي
    التي كان كانت قبل بعد عند عندما كل بين مع او ثم ان انه لم لا ذلك تلك اسم القران سفر سوره
    the a an of in on to is are was were be do does did who whom what which when where why how
    many much his her him he she it its they them their that this with for from by and or not
    before after about any all has have had s say says quran koran bible surah book chapter
    genesis""").split())
STOP |= {stem(w) for w in STOP}
PLAIN_BOOKS = {"Job", "Ruth", "Numbers", "Judges", "Acts", "Mark", "Luke", "John", "James",
               "Daniel", "Joshua", "Jonah", "Ezra", "Samuel", "Amos", "Joel", "Micah", "Hosea",
               "Esther", "Titus", "Jude", "Romans", "Matthew", "Isaiah", "Jeremiah", "Ezekiel",
               "Nehemiah", "Zechariah"}         # also names of people or common words


class OllamaError(Exception):
    pass


def call(path, data):
    request = urllib.request.Request(
        SERVER + path, data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=1800) as reply:
            return json.loads(reply.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise OllamaError("Ollama refused: " + e.read().decode("utf-8", "replace"))
    except (urllib.error.URLError, OSError) as e:
        raise OllamaError(f"Cannot get an answer from Ollama ({e}). Is it running?")


def embed(texts):
    v = np.array(call("/api/embed", {"model": SEARCH_MODEL, "input": texts})["embeddings"],
                 dtype="float32")
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)


def generate(model, prompt, form=None, **options):
    data = {"model": model, "prompt": prompt, "stream": False,
            "options": {**OPTIONS, **options}}
    if form:
        data["format"] = form
    return call("/api/generate", data)["response"].strip()


def fuse(lists):
    """Reciprocal rank fusion: a passage that is high in several lists comes first."""
    points = {}
    for one in lists:
        for rank, p in enumerate(one[:100]):
            points[p] = points.get(p, 0) + 1 / (60 + rank)
    return sorted(points, key=lambda p: -points[p])


def commentary_vectors(library):
    """Prepare the commentary search once: al-Saadi (Arabic Quran), al-Jalalayn (English
    Quran), and Jamieson, Fausset and Brown (Bible, English only)."""
    rows = library.rows(
        "SELECT scripture, lang, book, chapter, first, last, text FROM commentary WHERE "
        "author IN ('السعدي', 'Al-Jalalayn', 'Jamieson, Fausset and Brown') ORDER BY rowid")
    name = "vectors_commentary.npy"
    if os.path.exists(name) and len(np.load(name, mmap_mode="r")) == len(rows):
        return [r[:6] for r in rows], np.load(name)
    print(f"Preparing the commentary search, only once: {len(rows)} texts", flush=True)
    out = []
    for i in range(0, len(rows), 32):
        out.append(embed([plain(r[6][:1500]) or "-" for r in rows[i:i + 32]]))
        if i % 3200 == 0:
            print(f"  {i}/{len(rows)}", flush=True)
    vectors = np.concatenate(out)
    np.save("vectors_commentary_tmp.npy", vectors)
    os.replace("vectors_commentary_tmp.npy", name)
    return [r[:6] for r in rows], vectors


class Search:
    def __init__(self):
        for name in (DB, "vectors.npy"):
            if not os.path.exists(name):
                sys.exit(f"{name} is not in this folder. Run build_database.py first.")
        self.db = sqlite3.connect(DB, check_same_thread=False)
        self.lock = threading.Lock()
        self.vectors = np.load("vectors.npy")
        self.info = self.rows("SELECT scripture, lang, book, verses FROM passages ORDER BY id")
        if len(self.info) != len(self.vectors):
            sys.exit("The search files do not match. Run build_database.py again.")
        self.names = {(s, n): (en, ar) for s, n, en, ar in self.rows("SELECT * FROM names")}
        self.kind = np.array([s for s, *_ in self.info])
        self.lang = np.array([i[1] for i in self.info])
        self.book = np.array([i[2] for i in self.info])
        self.everything = {lang: " ".join(plain(t) for t, in self.rows(
            "SELECT text FROM verses WHERE lang=?", lang)) for lang in ("ar", "en")}

        place = {r[0]: r[1:] for r in self.rows(
            "SELECT rowid, scripture, book, chapter, verse FROM verses")}
        self.place = [place[json.loads(i[3])[0]] for i in self.info]
        self.stories = {}
        self.reranker = None            # loaded only when it is used
        self.contains, self.asked, self.notes = {}, {}, None

    def story(self, n):
        """Passages inside the story of prophet number n (or up to 10 verses from it)."""
        if n not in self.stories:
            zones = {}
            for part in self.prophet(n)["parts"]:
                for p in part["passages"]:
                    zones.setdefault((part["scripture"], p["book"], p["chapter"]), []).append(
                        (p["first"] - 13, p["last"] + 10))
            self.stories[n] = np.array([any(a <= v <= b for a, b in zones.get((s, k, c), []))
                                        for s, k, c, v in self.place])
        return self.stories[n]

    def rows(self, sql, *values):
        with self.lock:
            return self.db.execute(sql, values).fetchall()

    def label(self, scripture, lang, book, chapter, verse):
        if scripture == "quran":
            return f"{'القرآن' if lang == 'ar' else 'Quran'} {chapter}:{verse}"
        return f"{self.names['bible', book][lang == 'ar']} {chapter}:{verse}"

    def span(self, scripture, lang, book, chapter, first, last):
        ref = self.label(scripture, lang, book, chapter, first)
        if last != first:
            ref += "–" + (str(last) if last < 999 else "آخر الإصحاح" if lang == "ar"
                          else "end of chapter")
        return ref

    def full(self, row):
        """One complete commentary text, exactly as the source gave it."""
        return {"text": self.rows("SELECT text FROM commentary WHERE rowid=?", row)[0][0]}

    def on(self, scripture, book, chapter, verse, end=None):
        """Every complete commentary on the verses, in both languages."""
        return [{"author": a, "text": t, "scripture": scripture,
                 "reference": self.span(scripture, lang, book, chapter, f, l)}
                for a, lang, f, l, t in self.rows(
                    "SELECT author, lang, first, last, text FROM commentary WHERE scripture=? "
                    "AND book=? AND chapter=? AND first<=? AND last>=? ORDER BY lang DESC, rowid",
                    scripture, book, chapter, end or verse, verse)]

    def books(self):
        last = dict(self.rows("SELECT book, MAX(chapter) FROM verses WHERE scripture='bible' "
                              "GROUP BY book"))
        return {kind: [{"number": n, "en": en, "ar": ar, "chapters": last.get(n, 1)}
                       for (s, n), (en, ar) in sorted(self.names.items()) if s == kind]
                for kind in ("quran", "bible")}

    def scope(self, question):
        """Which scripture, and which Bible book or surah, does the question name?"""
        q = " " + plain(question) + " "
        quran = bool(re.search(r"\b(quran|koran|qur an|surah|sura|القران|بالقران|سوره)\b", q))
        bible = bool(re.search(r"\b(bible|gospels?|torah|testament|المقدس|الانجيل|انجيل|"
                               r"التوراه|سفر|العهد)\b", q))
        book = surah = None
        for (scripture, n), (en, ar) in self.names.items():
            e, a = plain(en), plain(ar)
            if scripture == "bible":
                a = a[2:] if a.startswith("ال") else a
                hit = re.search(rf"\b(سفر|انجيل) (ال)?{re.escape(a)}\b", q)
                if en in PLAIN_BOOKS or en.split()[-1] in PLAIN_BOOKS:
                    hit = hit or re.search(rf"\b(book|gospel|gospel according) (of|to) {e}\b", q)
                else:
                    hit = hit or re.search(rf"\b{e}\b", q)
                if hit:
                    bible, book = True, n
            elif (re.search(rf"\b(surah|sura) (al |an |ar |as |at |ad |az |ash )?{e}\b", q)
                  or f" {a} " in q):
                surah = n
        return quran, bible, book, surah

    def narrow(self, question, only):
        """The scope of the question, but in one scripture when only is given."""
        quran, bible, book, surah = self.scope(question)
        if only:
            return only == "quran", only == "bible", book, surah
        return quran, bible, book, surah

    def base(self, question, lang, scope=None):
        """The normal search: [(scripture, passages from best to worst)] and the books."""
        quran, bible, book, surah = scope or self.scope(question)
        scriptures = [s for s, on in (("quran", quran), ("bible", bible)) if on]
        both = len(scriptures) != 1
        vector = embed([plain(question)])[0]
        close = self.vectors @ vector
        words = [w for w in search_words(question).split() if w not in STOP and len(w) > 1]
        inside = np.zeros(len(self.info), bool)
        for n, (_, in_quran, in_bible, other) in enumerate(PROPHETS):   # Yusuf = Joseph ...
            same = {stem(w) for w in plain(f"{in_quran} {in_bible} {other}").split()}
            if same & set(words):
                words += [w for w in same if w not in words]
                inside |= self.story(n)
        match = " OR ".join(f'"{w}"' for w in words)
        by_words = [i for i, in self.rows("SELECT rowid FROM words WHERE words MATCH ? "
                                          "ORDER BY rank LIMIT 3000", match)] if match else []
        result = []
        for scripture in (["quran", "bible"] if both else scriptures):
            allowed = (self.kind == scripture) & (self.lang == lang)
            if scripture == "bible" and book:
                allowed &= self.book == book
            if scripture == "quran" and surah:
                in_surah = {r for r, in self.rows("SELECT rowid FROM verses WHERE "
                            "scripture='quran' AND chapter=? AND lang=?", surah, lang)}
                allowed &= np.array([json.loads(i[3])[0] in in_surah if ok else False
                                     for i, ok in zip(self.info, allowed)])
            points = {}
            ids = np.flatnonzero(allowed)
            for rank, i in enumerate(ids[np.argsort(-close[ids])][:100]):
                points[int(i)] = 1 / (60 + rank)
            for rank, i in enumerate([i for i in by_words if allowed[i]][:100]):
                points[i] = points.get(i, 0) + 1 / (60 + rank)
            for i in points:
                points[i] += STORY * bool(inside[i])
            best = sorted(points, key=lambda i: -points[i])
            result.append((scripture, best))
        return result, scriptures

    def ranked(self, question, lang, method="normal", only=None):
        """Like base, with one of the METHODS."""
        if method not in METHODS:
            raise ValueError(f"unknown search method: {method}")
        scope = self.narrow(question, only)
        groups, scriptures = self.base(question, lang, scope)
        if method == "normal":
            return groups, scriptures
        lists = {s: [best] for s, best in groups}
        if method in ("languages", "all"):
            other = "en" if lang == "ar" else "ar"
            for s, best in self.base(question, other, scope)[0]:
                lists[s].append(self.same_verses(best[:100], lang))
        if method in ("rewrites", "all"):
            for text in self.rewrites(question, lang):
                for s, best in self.base(text, lang, scope)[0]:
                    lists[s].append(best)
        if method in ("commentary", "all"):
            for s in lists:
                lists[s].append(self.by_commentary(question, lang, s, scope))
        out = []
        for s, _ in groups:
            best = fuse(lists[s])
            if method == "rerank":
                best = self.rerank(question, best[:CANDIDATES], lang)
            elif method in ("combined", "all"):
                best = fuse([best, self.rerank(question, best[:CANDIDATES], lang)])
            out.append((s, best))
        return out, scriptures

    def passages_of(self, lang):
        """{(scripture, book, chapter, verse): passages that contain it}"""
        if lang not in self.contains:
            verse = {r[0]: r[1:] for r in self.rows(
                "SELECT rowid, scripture, book, chapter, verse FROM verses WHERE lang=?", lang)}
            found = {}
            for p, i in enumerate(self.info):
                if i[1] == lang:
                    for v in json.loads(i[3]):
                        found.setdefault(verse[v], []).append(p)
            self.contains[lang] = verse, found
        return self.contains[lang]

    def same_verses(self, passages, lang):
        """The same passages in the other language."""
        verse, _ = self.passages_of("en" if lang == "ar" else "ar")
        _, found = self.passages_of(lang)
        out = []
        for p in passages:
            count = {}
            for v in json.loads(self.info[p][3]):
                for q in found.get(verse[v], []):
                    count[q] = count.get(q, 0) + 1
            if count:
                best = max(count, key=lambda q: (count[q], -q))
                if best not in out:
                    out.append(best)
        return out

    def rewrites(self, question, lang):
        """The AI asks the same question in three other ways (used only to search)."""
        if question not in self.asked:
            form = {"type": "object", "required": ["questions"], "properties": {"questions": {
                "type": "array", "minItems": 3, "maxItems": 3, "items": {"type": "string"}}}}
            try:
                texts = json.loads(generate(REWRITER, REWRITE[lang] + "\n\n" + question,
                                            form))["questions"]
            except (ValueError, KeyError, TypeError):
                texts = []
            self.asked[question] = [t for t in texts if isinstance(t, str) and t.strip()][:3]
        return self.asked[question]

    def by_commentary(self, question, lang, scripture, scope):
        """Find verses through the real commentaries. The AI does not see these texts."""
        if self.notes is None:
            self.notes = commentary_vectors(self)
        rows, vectors = self.notes
        _, _, book, surah = scope
        near = vectors @ embed([plain(question)])[0]
        _, found = self.passages_of(lang)
        out = []
        for i in np.argsort(-near):
            s, clang, b, chapter, first, last = rows[i]
            if (s != scripture or (s == "quran" and clang != lang)
                    or (s == "bible" and book and b != book)
                    or (s == "quran" and surah and chapter != surah)):
                continue
            for v in range(first, min(last, first + 11) + 1):
                for p in found.get((s, b, chapter, v), [])[:1]:
                    if p not in out:
                        out.append(p)
            if len(out) >= 100:
                break
        return out[:100]

    def rerank(self, question, passages, lang):
        if self.reranker is None:
            from reranker import Reranker
            self.reranker = Reranker()
        texts = []
        for i in passages:
            ids = json.loads(self.info[i][3])
            verses = dict(self.rows(f"SELECT rowid, text FROM verses WHERE rowid IN "
                                    f"({','.join('?' * len(ids))})", *ids))
            text = " ".join(verses[v] for v in ids)
            texts.append(plain(text) if lang == "ar" else text)     # no vowel marks
        points = self.reranker.scores(question, texts)
        return [i for _, i in sorted(zip(points, passages), key=lambda p: -p[0])]

    def search(self, question, lang, method="normal", only=None):
        groups, scriptures = self.ranked(question, lang, method, only)
        both = len(groups) > 1
        chosen, order, tops = [], [], []
        for _, best in groups:
            best = best[:3 if both else PASSAGES]
            order += best
            if best:
                tops.append(json.loads(self.info[best[0]][3]))
        for i in order:
            chosen += [v for v in json.loads(self.info[i][3]) if v not in chosen]
        verses = {r[0]: r[1:] for r in self.rows(
            f"SELECT rowid, * FROM verses WHERE rowid IN ({','.join('?' * len(chosen))})",
            *chosen)}
        ordered = sorted(verses.values(), key=lambda v: (v[0] != "quran", v[2:5]))
        return ordered, [verses[t] for top in tops for t in top], scriptures

    def prophet(self, n):
        """Passages where the prophet's name is written, found by the program."""
        title, in_quran, in_bible, other = PROPHETS[n]
        out = {"title": title, "parts": []}
        for scripture, names in (("quran", in_quran), ("bible", in_bible)):
            if not names:
                continue
            pattern = re.compile(r"\b(" + "|".join(map(re.escape, names.split())) + r")\b")
            found = [r[:3] for r in self.rows(
                "SELECT book, chapter, verse, text FROM verses WHERE scripture=? AND lang='en'"
                " ORDER BY book, chapter, verse", scripture)
                if pattern.search(r[3].replace("’", "'"))]
            if scripture == "quran":    # the translation adds names, so use the Arabic
                arabic = next(w for w in other.split() if w > "\u0600")
                pattern = re.compile(rf"\b[وف]?[بلكي]?(ال)?{arabic}ا?\b")
                in_arabic = [r[:3] for r in self.rows(
                    "SELECT book, chapter, verse, text FROM verses WHERE scripture='quran' AND "
                    "lang='ar' ORDER BY chapter, verse") if pattern.search(plain(r[3]))]
                if arabic in ("هود", "صالح", "يحيي"):   # also ordinary words: check with English
                    in_arabic = [v for v in in_arabic if v in found]
                found = in_arabic
            groups = []
            for b, c, v in found:       # join verses that are close to each other
                if groups and groups[-1][:2] == [b, c] and v - groups[-1][3] <= 10:
                    groups[-1][3] = v
                    groups[-1][4] += 1
                else:
                    groups.append([b, c, v, v, 1])
            out["parts"].append({
                "scripture": scripture, "count": len(found),
                "passages": [{"book": b, "chapter": c, "first": f, "last": l, "times": t,
                              "reference": self.label(scripture, "en", b, c, f)
                              + (f"–{l}" if l != f else "")} for b, c, f, l, t in groups]})
        return out

    def read(self, scripture, lang, book, chapter, first, last):
        return [{"reference": self.label(scripture, lang, book, chapter, v), "text": t,
                 "book": book, "chapter": chapter, "verse": v}
                for v, t in self.rows(
                    "SELECT verse, text FROM verses WHERE scripture=? AND lang=? AND book=? AND "
                    "chapter=? AND verse BETWEEN ? AND ? ORDER BY verse",
                    scripture, lang, book, chapter, first, last)]
