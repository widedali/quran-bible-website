"""PART 3: THE ANSWER. It gives the verses to the AI, and the AI writes the answer."""
import json
import re

import numpy as np

from build_database import plain
from search import OPTIONS, OllamaError, Search, call, embed

RULES = {
    "ar": ("أجب عن السؤال اعتمادًا على الآيات التالية فقط. كل آية مسبوقة باسم كتابها "
           "ورقمها. انتبه إلى الكتاب المذكور في السؤال. إذا لم يكن الجواب في الآيات "
           "فقل إنه غير مذكور فيها. لا تكتب أي آية غير موجودة أدناه."),
    "en": ("Answer the question using only the verses below. Each verse starts with its "
           "book and number. Pay attention to which book the question asks about. If the "
           "answer is not in the verses, say that it is not stated in them. Do not write "
           "any verse that is not below."),
}
INSTRUCTION = {"ar": "أجب بجملة قصيرة واحدة باللغة العربية.",
               "en": "Answer in one short sentence in English."}
# The full chatbot reads verses AND commentaries, but must keep them apart.
RULES_BOTH = {
    "ar": ("أجب عن السؤال اعتمادًا على الآيات وكتب التفسير التالية فقط. ابحث عن الجواب في "
           "الآيات أولًا، واستعمل التفسير لفهم الآيات. انتبه إلى الكتاب المذكور في السؤال. "
           "إذا كان الاسم أو العدد أو التفصيل موجودًا في التفسير فقط، فقل إنه من التفسير وإن "
           "الآيات لا تذكره. إذا لم يكن الجواب في هذه النصوص فقل إنه غير مذكور فيها. لا تكتب "
           "أي آية غير موجودة أدناه."),
    "en": ("Answer the question using only the verses and commentaries below. Look for the "
           "answer in the verses first, and use the commentaries to understand the verses. "
           "Pay attention to which book the question asks about. If a name, a number or a "
           "detail is only in a commentary, say that it comes from the commentary and that "
           "the verses do not state it. If the answer is not in these texts, say that it is "
           "not stated in them. Do not write any verse that is not below."),
}
# One question to both books: the answer of each book is made apart.
ASK_ONE = {("ar", "quran"): "في القرآن: ", ("ar", "bible"): "في الكتاب المقدس: ",
           ("en", "quran"): "In the Quran: ", ("en", "bible"): "In the Bible: "}
BOTH = {
    "ar": ("فيما يلي جواب من القرآن وجواب من الكتاب المقدس عن سؤال واحد، مع الآيات. اكتب "
           "جملة عما يتشابه فيه الكتابان وجملة عما يختلفان فيه، باللغة العربية. استعمل هذه "
           "النصوص فقط، ولا تحكم أي كتاب هو الصحيح. إذا كان أحد الجوابين غير مذكور فقل إن "
           "المقارنة غير ممكنة."),
    "en": ("Below are an answer from the Quran and an answer from the Bible to one question, "
           "with verses. Write one sentence about what is similar and one sentence about "
           "what is different, in English. Use only these texts, and do not judge which book "
           "is right. If one of the answers is not stated, say that a comparison is not "
           "possible."),
}
PROOF = {
    "ar": ("اختر من الآيات أعلاه الآية التي تثبت هذا الجواب، أو آيتين أو ثلاثًا إذا لزم الأمر. "
           "إذا لم تثبته أي آية فاترك القائمة فارغة."),
    "en": ("From the verses above, choose the verse that proves this answer, or two or three "
           "verses if they are needed. If no verse proves it, leave the list empty."),
}
EVIDENCE = {
    "ar": ("اختر الآيات التي تساعد في الجواب عن هذا السؤال، بحد أقصى خمس آيات. إذا لم تساعد "
           "أي آية فاترك القائمة فارغة."),
    "en": ("Choose the verses that help to answer this question, five at most. If no verse "
           "helps, leave the list empty."),
}
# Each commentator is summarized alone, so the AI cannot mix or compare them.
EXPLAIN = {
    "ar": ("فيما يلي نص من كتاب تفسير واحد. اشرح في جملتين إلى أربع جمل باللغة العربية ما يقوله "
           "هذا النص عن السؤال. إذا شرح النص معنى شيء أو رمز فاذكر هذا الشرح. استعمل هذا "
           "النص فقط، ولا تضف شيئًا من عندك، ولا تحكم على النص. إذا لم يتكلم النص عن السؤال "
           "فقل ذلك فقط."),
    "en": ("Below is a text from one commentary. In two to four sentences in English, "
           "explain what this text says about the question. If the text explains the meaning of a "
           "thing or a symbol, include that explanation. Use only this text, add nothing of "
           "your own, and do not judge the text. If the text does not speak about the "
           "question, say only that."),
}
# Qwen sometimes writes Chinese or other letters inside an Arabic or English answer.
FOREIGN = re.compile("[\u0400-\u04ff\u0900-\u0dff\u0e00-\u0e7f\u3040-\u30ff"
                     "\u3400-\u9fff\uac00-\ud7af\uff00-\uffef]")
OFF_SUBJECT = re.compile(r"^\W*(?:(?:هذا )?(?:النص|التفسير) لا (?:يتحدث|يتكلم|يتناول|يذكر)|"
                         r"(?:the|this) (?:text|commentary) does not "
                         r"(?:\w+ )?(?:speak|talk|discuss|mention|address))", re.I)


THINKS = {}     # which models "think" with a long text before they answer


def generate(model, prompt, form=None, **options):
    """Ask the model. The long "thinking" of some new models is turned off.

    Sometimes the AI repeats the same letters without end, and Ollama stops it. Then try
    once more, a little differently. If it fails again, the reply is empty."""
    if model not in THINKS:
        THINKS[model] = "thinking" in call("/api/show", {"model": model}).get("capabilities", [])
    for more in ({}, {"temperature": 0.3, "seed": 7}):
        data = {"model": model, "stream": False,
                "options": {**OPTIONS, **options, **more}}
        if form:
            data["format"] = form
        try:
            if THINKS[model]:
                data.update(think=False, messages=[{"role": "user", "content": prompt}])
                text = call("/api/chat", data)["message"]["content"]
            else:
                text = call("/api/generate", {**data, "prompt": prompt})["response"]
            return re.sub(r"(?s)^.*</think>", "", text).strip()
        except OllamaError as e:
            if "repeat limit" not in str(e):        # another problem: stop and show it
                raise
    return ""


def choose_evidence(model, lang, lines, labels, question):
    """The AI first chooses the useful verses, from the given list only."""
    form = {"type": "object", "required": ["verses"], "properties": {"verses": {
        "type": "array", "maxItems": 5, "items": {"type": "string", "enum": labels}}}}
    reply = generate(model, "\n".join(lines) + f"\n\n{question}\n\n" + EVIDENCE[lang], form)
    try:
        chosen = json.loads(reply)["verses"]
    except (ValueError, KeyError, TypeError):
        return []
    return [n for n, label in enumerate(labels) if label in chosen]


def choose_proof(model, lang, lines, labels, question, answer):
    """The AI chooses verse references. It can only choose from the given list."""
    form = {"type": "object", "required": ["proof"], "properties": {"proof": {
        "type": "array", "maxItems": 3, "items": {"type": "string", "enum": labels}}}}
    reply = generate(model, "\n".join(lines) + f"\n\n{question}\n{answer}\n\n"
                     + PROOF[lang], form)
    try:
        chosen = json.loads(reply)["proof"]
    except (ValueError, KeyError, TypeError):
        return []
    return [n for n, label in enumerate(labels) if label in chosen][:3]


def cut(text, size=900):
    """Cut a long commentary into pieces at the ends of lines or sentences."""
    pieces, now = [], ""
    for s in re.split(r"(?<=[.!?؟\n])\s+", text):
        while len(s) > 2 * size:                # a sentence with no stops
            at = s.rfind(" ", 0, size)
            at = at if at > 0 else size
            pieces.append((now + " " + s[:at]).strip())
            now, s = "", s[at:].strip()
        if now and len(now) + len(s) > size:
            pieces.append(now)
            now = s
        else:
            now = (now + " " + s).strip()
    return pieces + ([now] if now else [])


class Library(Search):
    """The search of part 2, and the answers."""

    def commentaries(self, question, lang, about, parts=1):
        """The part of each commentary, on the best passage, closest to the question.

        Only the question is used to choose, never the AI's answer. parts: how many
        pieces of about 900 letters to copy from the text of each author."""
        pieces, seen = [], set()
        for scripture, _, book, chapter, verse, _ in about:
            # the Bible commentaries are in English only
            clang = lang if scripture == "quran" else "en"
            for row, author, first, last, text in self.rows(
                    "SELECT rowid, author, first, last, text FROM commentary WHERE scripture=? AND "
                    "lang=? AND book=? AND chapter=? AND first<=? AND last>=?",
                    scripture, clang, book, chapter, verse, verse):
                if row in seen:
                    continue
                seen.add(row)
                for part in cut(text):
                    pieces.append((scripture, clang, book, chapter, first, last, author, part,
                                   row))
        if not pieces:
            return []
        target = embed([plain(question)])[0]
        scores = np.concatenate([embed([plain(p[7]) or "-" for p in pieces[i:i + 32]])
                                 for i in range(0, len(pieces), 32)]) @ target
        best = {}
        for i in np.argsort(-scores):       # the best pieces of one text of each author
            mine = best.setdefault((pieces[i][0], pieces[i][6]), [])
            if not mine or (len(mine) < parts and pieces[mine[0]][8] == pieces[i][8]):
                mine.append(i)
        out = []
        for mine in best.values():
            s, _, book, chapter, first, last, author, _, row = pieces[mine[0]]
            mine = sorted(mine)
            part = pieces[mine[0]][7]
            for a, z in zip(mine, mine[1:]):
                part += ("\n" if z == a + 1 else "\n[...]\n") + pieces[z][7]
            out.append({"author": author, "text": part, "scripture": s, "id": row,
                        "reference": self.span(s, lang, book, chapter, first, last)})
        famous = ("ابن كثير", "Ibn Kathir", "السعدي", "Matthew Henry")      # shown first
        return sorted(out, key=lambda c: (c["scripture"] != "quran", next(
            (n for n, name in enumerate(famous) if c["author"].startswith(name)), len(famous))))

    def explain(self, model, question, lang, parts, verses):
        """Every commentator is summarized alone, from his own text."""
        summaries, warnings, off, broken = [], [], [], []
        for p in parts:
            prompt = EXPLAIN[lang] + "\n\n" + p["text"] + "\n\n" + question
            summary = generate(model, prompt)
            if FOREIGN.search(summary):         # letters of another language: try once more
                summary = generate(model, prompt, temperature=0.3, seed=7)
            name = f"{p['author']} ({p['reference']})"
            if FOREIGN.search(summary):
                broken.append(name)
                continue
            if OFF_SUBJECT.match(summary):
                off.append(name)
                continue
            summaries.append(f"{name}: {summary}")
            warnings += [f"{p['author']}: {w}"
                         for w in self.check(summary, lang, verses, p["text"])]
        comma = "، " if lang == "ar" else "; "
        if off:
            summaries.append(("لم يجد الذكاء الاصطناعي جوابًا عن السؤال في نصوص: " if lang == "ar"
                              else "The AI found no answer to the question in the texts of: ")
                             + comma.join(off))
        if broken:
            warnings.append("The AI mixed languages, so its summary is not shown. Read the "
                            "text itself: " + "; ".join(broken))
        return "\n\n".join(summaries), warnings

    def summary(self, row, text, question, lang, model):
        """What one commentator says, only when the reader clicks his name."""
        found = self.rows("SELECT scripture, book, chapter, first, last, author, text FROM "
                          "commentary WHERE rowid=?", row)
        if not found:
            raise ValueError("this commentary is not in the database")
        scripture, book, chapter, first, last, author, full = found[0]
        if any(piece.strip() not in full for piece in text.split("\n[...]\n")):
            text = full[:2700]          # only words that are really in the database
        verses = self.rows("SELECT * FROM verses WHERE scripture=? AND lang=? AND book=? AND "
                           "chapter=? AND verse BETWEEN ? AND ?", scripture, lang, book, chapter,
                           first, last)
        part = {"author": author, "text": text,
                "reference": self.span(scripture, lang, book, chapter, first, last)}
        said, warnings = self.explain(model, question, lang, [part], verses)
        return {"model": model, "warnings": warnings,
                "summary": said.removeprefix(f"{author} ({part['reference']}): ")}

    def example_questions(self):
        """The questions that the Ask page shows. one: the question names one book."""
        from topics import QUESTIONS, TOPICS
        out = [{"group": t[0], "en": t[3], "ar": t[4], "one": False} for t in TOPICS]
        out += [{"group": g, "en": en, "ar": ar, "one": en.startswith("In the ")}
                for g, en, ar in QUESTIONS]
        return out

    def topics(self):
        """The Compare page. The verses are read from the database when it is opened."""
        from topics import TOPICS
        number = {en: n for (s, n), (en, _) in self.names.items() if s == "bible"}
        out = []
        for group, en, ar, question, question_ar, quran, bible, note in TOPICS:
            refs = []
            for ref in quran + bible:
                book, chapter, first, last = re.fullmatch(
                    r"(?:(.+) )?(\d+):(\d+)(?:-(\d+))?", ref).groups()
                refs.append({"scripture": "bible" if book else "quran",
                             "book": number[book] if book else 1, "chapter": int(chapter),
                             "first": int(first), "last": int(last or first),
                             "reference": ref if book else f"Quran {ref}"})
            out.append({"group": group, "en": en, "ar": ar, "question": question,
                        "question_ar": question_ar, "refs": refs, "note": note})
        return out

    def topic_explanation(self, n, scripture, lang, model):
        """The commentators on the verses of one topic of the Compare page."""
        t = self.topics()[n]
        question = t["question_ar"] if lang == "ar" else t["question"]
        verses = [v for f in t["refs"] if f["scripture"] == scripture for v in self.rows(
            "SELECT * FROM verses WHERE scripture=? AND lang=? AND book=? AND chapter=? AND "
            "verse BETWEEN ? AND ?", scripture, lang, f["book"], f["chapter"], f["first"],
            f["last"])]
        parts = self.commentaries(question, lang, verses, 2)
        return {"model": model, "question": question, "language": lang, "commentaries": parts}

    def check(self, answer, lang, given, extra=""):
        """Warnings about quotations and verse numbers that were not given."""
        notes = []
        if FOREIGN.search(answer):
            notes.append("The AI mixed another language into this answer. Be careful with it.")
        quotes = re.findall("«([^»]+)»|“([^”]+)”|\"([^\"]+)\"|﴿([^﴾]+)﴾", answer)
        for q in (plain(next(x for x in q if x)) for q in quotes):
            if len(q.split()) >= 4 and q not in self.everything[lang] and q not in plain(extra):
                notes.append("A quotation in this answer is NOT in the database: "
                             "it may be invented.")
                break
        numbers = {f"{v[3]}:{v[4]}" for v in given}
        # a verse range such as 12:5-9 is checked by its first number
        wrong = [n for n in re.findall(r"\b\d{1,3}:\d{1,3}\b", answer) if n not in numbers
                 and n not in extra]
        if wrong:
            notes.append("This verse number was not among the verses given to the AI: "
                         + ", ".join(sorted(set(wrong))))
        return notes

    def prepare(self, question, lang, model, method="normal", evidence=False, only=None):
        """Search the verses, and let the AI choose the useful ones (evidence)."""
        verses, top, scriptures = self.search(question, lang, method, only)
        if only:
            question = ASK_ONE[lang, only] + question
        labels = [self.label(*v[:5]) for v in verses]
        lines = [f"{label} | {v[5]}" for label, v in zip(labels, verses)]
        prompt_lines = lines
        if evidence and lines:      # evidence first: keep the chosen verses and neighbours
            chosen = choose_evidence(model, lang, lines, labels, question)
            if chosen:
                near = {n for c in chosen for n in range(c - 1, c + 2)
                        if 0 <= n < len(verses) and verses[n][:4] == verses[c][:4]
                        and abs(verses[n][4] - verses[c][4]) <= 1}
                prompt_lines = [lines[n] for n in sorted(near)]
        return {"question": question, "verses": verses, "top": top, "scriptures": scriptures,
                "labels": labels, "lines": lines, "prompt_lines": prompt_lines}

    def answer(self, question, model, use_commentary=True, explain=True,
               method="normal", evidence=False, only=None, ready=None, summaries=True):
        """use_commentary: the short answer also reads the commentaries (more mixing in
        our test). explain: the commentaries are summarized apart, and a proof is chosen.
        ready: the result of prepare, to use the same verses again.
        summaries: False means that the website asks for each summary later (summary)."""
        lang = "ar" if re.search("[\u0600-\u06ff]", question) else "en"
        ready = ready or self.prepare(question, lang, model, method, evidence, only)
        question, verses, labels = ready["question"], ready["verses"], ready["labels"]
        lines = ready["lines"]
        shown = [{"reference": label, "text": v[5], "scripture": v[0],
                  "key": (f"Quran {v[3]}:{v[4]}" if v[0] == "quran" else
                          f"{self.names['bible', v[2]][0]} {v[3]}:{v[4]}")}
                 for label, v in zip(labels, verses)]
        parts, given = [], ""
        rules, heading = RULES[lang], ""
        if use_commentary or explain:
            parts = self.commentaries(question, lang, ready["top"], 1 if use_commentary else 2)
        if use_commentary:
            given = "\n\n".join(f"[{p['author']}, {p['reference']}]\n{p['text']}"
                                for p in parts)
            rules = RULES_BOTH[lang]
            heading = "الآيات:\n" if lang == "ar" else "VERSES:\n"
            if given:
                given = ("\n\nالتفسير:\n" if lang == "ar" else "\n\nCOMMENTARIES:\n") + given
        prompt = (rules + "\n\n" + heading + "\n".join(ready["prompt_lines"]) + given + "\n\n"
                  + question + "\n" + INSTRUCTION[lang])
        text = generate(model, prompt)
        result = {"model": model, "language": lang, "answer": text,
                  "searched": ready["scriptures"] or ["quran", "bible"],
                  "warnings": self.check(text, lang, verses, given),
                  "verses": shown, "proof": [], "commentaries": parts,
                  "explanation": "", "explanation_warnings": []}
        if (use_commentary or explain) and lines:
            result["proof"] = [shown[n] for n in
                               choose_proof(model, lang, lines, labels, question, text)]
        if explain and parts and summaries:
            result["explanation"], result["explanation_warnings"] = self.explain(
                model, question, lang, parts, verses)
        return result

    def answer_both(self, question, model, alone=False, **options):
        """The same question to the Quran and to the Bible, then a short comparison."""
        lang = "ar" if re.search("[\u0600-\u06ff]", question) else "en"
        # "In the Quran, who is Adam?" becomes "who is Adam?", to ask it to both books
        plain_question = re.sub(
            r"\b(in|according to) the (holy )?(quran|qur.an|koran|bible)( and the (holy )?"
            r"(quran|qur.an|koran|bible))?\b,?\s*|(في|حسب|بحسب) (القرآن|القران|الكتاب المقدس)"
            r"( الكريم)?( و(في )?(القرآن|الكتاب المقدس))?،?\s*", "", question,
            flags=re.I).strip() or question
        parts = {s: self.answer(plain_question, model, only=s, **options)
                 for s in ("quran", "bible")}
        given = "\n\n".join(
            f"{ASK_ONE[lang, s]}{p['answer']}\n" + "\n".join(
                f"{v['reference']} | {v['text']}" for v in p["proof"] or p["verses"][:4])
            for s, p in parts.items())
        text = generate(model, BOTH[lang] + "\n\n" + plain_question + "\n\n" + given)
        shown = parts["quran"]["verses"] + parts["bible"]["verses"]
        numbers = {v["key"].rsplit(" ", 1)[1] for v in shown}
        warnings = self.check(text, lang, [], " ".join(numbers) + " " + given)
        result = {"question": plain_question, "model": model, **parts, "comparison": text,
                  "comparison_warnings": warnings, "alone": None}
        if alone:       # the model without the database, as in the test
            result["alone"] = {s: generate(model, ASK_ONE[lang, s] + plain_question + "\n"
                                           + INSTRUCTION[lang]) for s in parts}
        return result
