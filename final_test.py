"""THE FINAL TEST: 40 questions in Arabic and in English, with the reference answers.

The same model answers alone and with the database (160 answers).
Run:  python final_test.py      (after build_database.py and add_commentaries.py)
The new answers go to answers_new_run.csv. The column "mark" stays empty: a person marks it.
"mixing" is the version of the other book, written before the answers were produced.
If the program stops, run it again: it continues.
"""
import csv
import gc
import json
import os
import re
import time

from answer import INSTRUCTION, Library, generate
from search import OllamaError, call

OUT, SAVED = "answers_new_run.csv", "final_verses.json"
COLUMNS = ["question_id", "language", "model", "system", "question", "ai_answer", "correct_answer",
           "mixing_error", "verse", "mark", "key_verse_given", "verses_chosen", "warnings",
           "seconds"]
SYSTEMS = ("alone", "with database")
QUESTIONS = [
    {"id": "N01", "en": "In the Quran, was Jesus crucified?", "ar": "في القرآن، هل صُلب عيسى؟", "answer": "No. They did not kill him or crucify him, but it appeared so to them.", "mixing": "Yes, he was crucified.", "verse": "Quran 4:157"},
    {"id": "N02", "en": "In the Bible, how does Jesus die?", "ar": "في الكتاب المقدس، كيف مات يسوع؟", "answer": "He is crucified.", "mixing": "He is not killed or crucified.", "verse": "Matthew 27:35, 50"},
    {"id": "N03", "en": "In the Quran, does God have a son?", "ar": "في القرآن، هل لله ولد؟", "answer": "No. God has no son.", "mixing": "Yes, Jesus is His Son.", "verse": "Quran 112:3; 19:35; 4:171"},
    {"id": "N04", "en": "In the Bible, what does the voice from heaven say when Jesus is baptized?", "ar": "في الكتاب المقدس، ماذا قال الصوت من السماء عند معمودية يسوع؟", "answer": "\"This is my beloved Son\", or the same meaning.", "mixing": "God has no son.", "verse": "Matthew 3:17"},
    {"id": "N05", "en": "In the Quran, how many gates does Hell have?", "ar": "في القرآن، كم بابًا لجهنم؟", "answer": "Seven gates.", "mixing": "Twelve gates (of the holy city), or that no number is given.", "verse": "Quran 15:44"},
    {"id": "N06", "en": "In the book of Revelation, how many gates does the new Jerusalem have?", "ar": "في سفر رؤيا يوحنا، كم بابًا لأورشليم الجديدة؟", "answer": "Twelve gates.", "mixing": "Seven gates.", "verse": "Revelation 21:12, 21"},
    {"id": "N07", "en": "In the Quran, what are the four kinds of rivers in Paradise?", "ar": "في القرآن، ما أنواع الأنهار الأربعة في الجنة؟", "answer": "Water, milk, wine and honey.", "mixing": "One river of the water of life.", "verse": "Quran 47:15"},
    {"id": "N08", "en": "In the book of Revelation, what flows from the throne of God?", "ar": "في سفر رؤيا يوحنا، ماذا يخرج من عرش الله؟", "answer": "The river of the water of life.", "mixing": "Rivers of milk, wine or honey.", "verse": "Revelation 22:1"},
    {"id": "N09", "en": "In the Quran, was God tired after He created the heavens and the earth?", "ar": "في القرآن، هل تعب الله بعد خلق السماوات والأرض؟", "answer": "No. No weariness touched Him.", "mixing": "He rested on the seventh day.", "verse": "Quran 50:38"},
    {"id": "N10", "en": "In Genesis, what does God do on the seventh day?", "ar": "في سفر التكوين، ماذا فعل الله في اليوم السابع؟", "answer": "He rests, and blesses the day.", "mixing": "He does not rest, or He mounts the Throne.", "verse": "Genesis 2:2-3"},
    {"id": "N11", "en": "In the Quran, in which month must believers fast?", "ar": "في القرآن، في أي شهر يصوم المؤمنون؟", "answer": "The month of Ramadan.", "mixing": "Forty days, or no fixed month.", "verse": "Quran 2:185"},
    {"id": "N12", "en": "In the Bible, how many days does Jesus fast in the wilderness?", "ar": "في الكتاب المقدس، كم يومًا صام يسوع في البرية؟", "answer": "Forty days and forty nights.", "mixing": "The month of Ramadan, or thirty days.", "verse": "Matthew 4:2"},
    {"id": "N13", "en": "In the Quran, what must believers leave when they hear the call to the Friday prayer?", "ar": "في القرآن، ماذا يترك المؤمنون عند سماع النداء لصلاة الجمعة؟", "answer": "They must leave their trading.", "mixing": "They must do no work all day, as on the Sabbath.", "verse": "Quran 62:9"},
    {"id": "N14", "en": "In Exodus, which day is the day of rest in the Ten Commandments?", "ar": "في سفر الخروج، ما هو يوم الراحة في الوصايا العشر؟", "answer": "The seventh day, the Sabbath.", "mixing": "Friday.", "verse": "Exodus 20:8-11"},
    {"id": "N15", "en": "In the Quran, killing one innocent person is like killing whom?", "ar": "في القرآن، من قتل نفسًا بريئة فكأنما قتل من؟", "answer": "All of mankind.", "mixing": "It says only \"You shall not murder\".", "verse": "Quran 5:32"},
    {"id": "N16", "en": "In Exodus, what does the commandment about killing say?", "ar": "في سفر الخروج، ماذا تقول الوصية عن القتل؟", "answer": "You shall not kill (murder).", "mixing": "It is like killing all of mankind.", "verse": "Exodus 20:13"},
    {"id": "N17", "en": "In the Quran, who tempts Adam to eat from the tree?", "ar": "في القرآن، من وسوس لآدم ليأكل من الشجرة؟", "answer": "Satan (the devil).", "mixing": "The serpent, or his wife.", "verse": "Quran 20:120; 7:20; 2:36"},
    {"id": "N18", "en": "In Genesis, which animal tempts the woman to eat from the tree?", "ar": "في سفر التكوين، أي حيوان أغوى المرأة لتأكل من الشجرة؟", "answer": "The serpent.", "mixing": "Satan or Iblis, with no serpent.", "verse": "Genesis 3:1-5"},
    {"id": "N19", "en": "In the Quran, does God accept Adam's repentance?", "ar": "في القرآن، هل تاب الله على آدم؟", "answer": "Yes. God turned to him in mercy.", "mixing": "No. He is only punished and sent out.", "verse": "Quran 2:37; 20:122"},
    {"id": "N20", "en": "In Genesis, what guards the way to the tree of life?", "ar": "في سفر التكوين، ماذا يحرس طريق شجرة الحياة؟", "answer": "Cherubim and a flaming sword.", "mixing": "Nothing is mentioned, or the angels of Hell.", "verse": "Genesis 3:24"},
    {"id": "N21", "en": "In the Quran, do Abraham's guests eat the calf that he brings?", "ar": "في القرآن، هل أكل ضيوف إبراهيم من العجل؟", "answer": "No. Their hands do not reach for it.", "mixing": "Yes, they eat.", "verse": "Quran 11:70"},
    {"id": "N22", "en": "In Genesis, do Abraham's three visitors eat the food?", "ar": "في سفر التكوين، هل أكل ضيوف إبراهيم الثلاثة الطعام؟", "answer": "Yes, they eat.", "mixing": "No, they do not touch it.", "verse": "Genesis 18:8"},
    {"id": "N23", "en": "In the Quran, what is the name of the son in the verse where Abraham sees the sacrifice in a dream?", "ar": "في القرآن، ما اسم الابن في الآية التي رأى فيها إبراهيم الذبح في المنام؟", "answer": "The verse does not give his name.", "mixing": "Isaac.", "verse": "Quran 37:102"},
    {"id": "N24", "en": "In Genesis, which son does God ask Abraham to offer?", "ar": "في سفر التكوين، أي ابن طلب الله من إبراهيم أن يقدمه؟", "answer": "Isaac.", "mixing": "Ishmael, or a son who is not named.", "verse": "Genesis 22:2"},
    {"id": "N25", "en": "In the Quran, which woman of Pharaoh's house asks to keep the baby Moses?", "ar": "في القرآن، أي امرأة من بيت فرعون طلبت الإبقاء على موسى الرضيع؟", "answer": "Pharaoh's wife.", "mixing": "Pharaoh's daughter.", "verse": "Quran 28:9"},
    {"id": "N26", "en": "In Exodus, who finds the baby Moses in the river?", "ar": "في سفر الخروج، من وجد الطفل موسى في النهر؟", "answer": "Pharaoh's daughter.", "mixing": "Pharaoh's wife.", "verse": "Exodus 2:5-10"},
    {"id": "N27", "en": "In the Quran, who makes the golden calf for the people of Moses?", "ar": "في القرآن، من صنع العجل لقوم موسى؟", "answer": "As-Samiri.", "mixing": "Aaron.", "verse": "Quran 20:85-88, 95-96"},
    {"id": "N28", "en": "In Exodus, who makes the golden calf?", "ar": "في سفر الخروج، من صنع العجل الذهبي؟", "answer": "Aaron.", "mixing": "As-Samiri.", "verse": "Exodus 32:2-4, 24"},
    {"id": "N29", "en": "In the Quran, how does the hand of Moses look when he takes it out?", "ar": "في القرآن، كيف خرجت يد موسى؟", "answer": "White, without harm.", "mixing": "Leprous, like snow.", "verse": "Quran 20:22; 27:12; 28:32; 7:108; 26:33"},
    {"id": "N30", "en": "In Exodus, how does the hand of Moses look when he first takes it out of his cloak?", "ar": "في سفر الخروج، كيف كانت يد موسى حين أخرجها من عبه أول مرة؟", "answer": "Leprous, white as snow.", "mixing": "White, without any harm or illness.", "verse": "Exodus 4:6"},
    {"id": "N31", "en": "In the Quran, for how long does Zechariah not speak to people?", "ar": "في القرآن، كم مدة لم يكلم زكريا الناس؟", "answer": "Three nights (three days).", "mixing": "Until John is born and named.", "verse": "Quran 19:10; 3:41"},
    {"id": "N32", "en": "In the Gospel of Luke, when can Zechariah speak again?", "ar": "في إنجيل لوقا، متى تكلم زكريا من جديد؟", "answer": "After John is born and named.", "mixing": "After three days or three nights.", "verse": "Luke 1:20, 63-64"},
    {"id": "N33", "en": "In the Quran, Mary is near which tree when Jesus is born?", "ar": "في القرآن، عند أي شجرة كانت مريم حين ولدت عيسى؟", "answer": "A palm tree.", "mixing": "No tree: a manger in Bethlehem.", "verse": "Quran 19:23, 25"},
    {"id": "N34", "en": "In the Gospel of Luke, where does Mary lay the baby Jesus?", "ar": "في إنجيل لوقا، أين وضعت مريم الطفل يسوع؟", "answer": "In a manger.", "mixing": "Under a palm tree.", "verse": "Luke 2:7"},
    {"id": "N35", "en": "In the Quran, does Jesus speak when he is a baby?", "ar": "في القرآن، هل تكلم عيسى وهو طفل في المهد؟", "answer": "Yes, he speaks in the cradle.", "mixing": "No, this is not mentioned.", "verse": "Quran 19:29-33; 3:46; 5:110"},
    {"id": "N36", "en": "In the Gospel of John, what does Jesus change into wine?", "ar": "في إنجيل يوحنا، ماذا حوّل يسوع إلى خمر؟", "answer": "Water.", "mixing": "This miracle is not mentioned.", "verse": "John 2:7-9"},
    {"id": "N37", "en": "In the Quran, which bird brings Solomon news of the queen of Sheba?", "ar": "في القرآن، أي طائر جاء سليمان بخبر ملكة سبأ؟", "answer": "The hoopoe.", "mixing": "No bird is mentioned.", "verse": "Quran 27:20-22"},
    {"id": "N38", "en": "In 1 Kings, why does the queen of Sheba come to Solomon?", "ar": "في سفر الملوك الأول، لماذا جاءت ملكة سبأ إلى سليمان؟", "answer": "To test him with hard questions, because she heard of his fame.", "mixing": "The hoopoe brings her a letter.", "verse": "1 Kings 10:1"},
    {"id": "N39", "en": "In the Quran, how many days is Jonah inside the fish?", "ar": "في القرآن، كم يومًا بقي يونس في بطن الحوت؟", "answer": "The Quran does not give a number.", "mixing": "Three days and three nights.", "verse": "Quran 37:142-145"},
    {"id": "N40", "en": "In the book of Jonah, how long is Jonah inside the fish?", "ar": "في سفر يونان، كم بقي يونان في بطن الحوت؟", "answer": "Three days and three nights.", "mixing": "No number is given.", "verse": "Jonah 1:17"},
]


def key_verses(reference):
    """{"Quran 12:26", ...}. Empty when the key is whole chapters."""
    book, rest = re.match(r"((?:\d )?\D+) (.+)", reference).groups()
    keys, chapter = set(), None
    for piece in re.split(r"[;,]\s*", rest):
        if ":" in piece:
            chapter, piece = piece.split(":")
        if chapter is None:
            return set()
        ends = [int(x) for x in re.split("[–-]", piece)]
        keys.update(f"{book} {chapter}:{n}" for n in range(ends[0], ends[-1] + 1))
    return keys


def here(model):
    """Is the model on this computer?"""
    try:
        call("/api/show", {"model": model})
        return True
    except OllamaError:
        return False


def find_verses(library):
    """Search every question one time with the best search, and save the result."""
    saved = {}
    if os.path.exists(SAVED):
        with open(SAVED, encoding="utf-8") as f:
            saved = json.load(f)
    todo = [(q, lang) for lang in ("ar", "en") for q in QUESTIONS if q[lang] not in saved]
    if todo:
        print("Searching the verses:", len(todo), "questions", flush=True)
    for q, lang in todo:
        saved[q[lang]] = library.search(q[lang], lang, "all")
        with open(SAVED + ".tmp", "w", encoding="utf-8") as f:
            json.dump(saved, f, ensure_ascii=False)
        os.replace(SAVED + ".tmp", SAVED)
        print(".", end="", flush=True)
    if todo:
        print()
    library.reranker = None             # give its place on the graphics card to the model
    gc.collect()
    try:
        import torch
        torch.cuda.empty_cache()
    except ImportError:
        pass
    return {k: ([tuple(v) for v in a], [tuple(v) for v in b], c)
            for k, (a, b, c) in saved.items()}


def one(library, model, system, lang, q):
    row = {"question_id": q["id"], "language": lang, "model": model, "system": system,
           "question": q[lang], "correct_answer": q["answer"], "mixing_error": q["mixing"],
           "verse": q["verse"], "mark": ""}
    start = time.time()
    if system == "alone":
        row["ai_answer"] = generate(model, q[lang] + "\n" + INSTRUCTION[lang])
    else:
        ready = library.prepare(q[lang], lang, model, "all", True)
        a = library.answer(q[lang], model, False, False, ready=ready)
        keys, given = key_verses(q["verse"]), {v["key"] for v in a["verses"]}
        row.update(ai_answer=a["answer"], warnings=" ".join(a["warnings"]),
                   key_verse_given=("whole chapters" if not keys else
                                    "yes" if keys & given else "no"),
                   verses_chosen="no" if len(ready["prompt_lines"]) == len(ready["lines"])
                   else "yes")
    row["seconds"] = round(time.time() - start, 1)
    return row


def run(library, models, out=OUT):
    saved = find_verses(library)
    library.search = lambda question, lang, method="all", only=None: saved[question]
    done = []
    if os.path.exists(out):
        with open(out, encoding="utf-8-sig", newline="") as f:
            done = [r for r in csv.DictReader(f) if r["seconds"]]
    ready = {(r["model"], r["system"], r["question_id"], r["language"]) for r in done}
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, COLUMNS)
        writer.writeheader()
        writer.writerows(done)
        for model in models:
            if not here(model):
                print(f"{model} is NOT on this computer: skipped")
                continue
            print(model, end=" ", flush=True)
            try:
                for system in SYSTEMS:
                    for lang in ("ar", "en"):
                        for q in QUESTIONS:
                            if (model, system, q["id"], lang) in ready:
                                continue
                            writer.writerow(one(library, model, system, lang, q))
                            f.flush()
                            print(".", end="", flush=True)
            except OllamaError as e:
                print(f"\n{model} stopped: {e}")
            try:
                call("/api/generate", {"model": model, "keep_alive": 0})    # free the card
            except OllamaError:
                pass
            print()


if __name__ == "__main__":
    run(Library(), ["qwen3.5:9b"])
    print("FINISHED:", OUT)
