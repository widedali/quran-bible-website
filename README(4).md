# Quran and Bible study

## ▶ [Open the website](https://widedali.github.io/quran-bible-website/)

The website is online. You do not need to install anything. You can:

- compare the two books on 50 topics, with [the explanations of old commentators](https://widedali.github.io/quran-bible-website/#compare)
- see [our test](https://widedali.github.io/quran-bible-website/#test) of an AI model with and without a verse database
- read the stories of 25 prophets and the complete texts

The online website cannot answer new questions, because the AI needs a graphics card. To ask
your own questions, run the full version on your computer.

# The full version, on your own computer

The full version answers questions about the Quran and the Bible in Arabic and English. It first
finds the verses in a database, and then a language model answers from these verses.
Every verse shown as proof is copied from the database, not written by the model.
It runs with [Ollama](https://ollama.com).

## What you need

- Python 3.10 or newer
- Ollama
- A graphics card. We used 8 GB of memory (RTX 4070 Laptop)

## How to run it

```bash
pip install -r requirements.txt

ollama pull bge-m3
ollama pull qwen2.5:7b
ollama pull qwen3.5:9b

python build_database.py       # downloads the texts and builds the database (slow, one time)
python add_commentaries.py     # adds more commentaries
python chatbot.py              # opens the website
```

Then open <http://localhost:8765>. If a program stops, run it again: it continues.
The first start also downloads the reranker `BAAI/bge-reranker-v2-m3` from Hugging Face.

## What the checks can and cannot do

This is a question answering system that is limited to given verses and has citation checks.
It is **not** a verified religious authority.

- The program gives a warning for a long quotation that is not in the database, for a verse number
  that was not given to the model, and for letters of another language.
- It cannot see if the model understood a real verse wrongly. In our final test, 8 of the 80
  answers of the system were not correct, and none of the 80 answers had a warning.
- So always read the verses shown below the answer. The checks do not replace a religious scholar.

## Check our results

```bash
python check_results.py        # counts all results of the final test again (no AI model is needed)
python final_test.py           # asks the 40 questions again, in both languages (needs the full version)
```

`final_test.py` contains the questions, the reference answers and the version of the other book.
The rules for the marks, with examples, are in
[ANNOTATION_GUIDE.md](ANNOTATION_GUIDE.md). New answers must be marked by a person. They can differ a little on another computer or with
another version of Ollama.

| Setting | Value |
|---|---|
| Ollama | version 0.40.22 |
| Model that answers | `qwen3.5:9b` (ID `56671c2ab938`), "thinking" turned off |
| Temperature, seed | 0, 42 |
| Longest answer, context | 300 tokens, 8192 tokens |
| Search | method `all`, 5 passages, reranker reads 50 |
| Model that rewrites the question | `qwen2.5:7b` (ID `845dbda0ea48`) |
| Embeddings, reranker | `bge-m3` (ID `790764642607`), `BAAI/bge-reranker-v2-m3` |

The instructions given to the model are at the top of `answer.py`.
The search method was chosen on 52 other questions about Joseph and Noah. An earlier version of
the system, with another answer model, had already been run on the 40 final questions.
The test is small: one model and 40 questions.

`check_results.py` also prints a checksum (SHA-256) of the two result files. The files of the article have:

```text
answers_final_marked.csv  f7bc3b6acd44cb20feeca9cc8d727993f45a5ac1a8d90fa00b62f151c68d9afb
reviewer_marks.csv        3d199fcc2c4c9e6a3d199b1f793ceab94306af6bf0a028c72139cfddae62d93b
```

## The pages of the full version

| Page | What it shows |
|---|---|
| Ask | a short answer, the verses that prove it, and the commentaries |
| Our system / Qwen | the same question with and without the database, and the final test |
| Compare | 50 topics with verses of both books |
| Prophets | the passages that name 25 prophets |
| Read | the complete texts in Arabic and English |
| Results | old test results; it is empty in this repository |
| Sources | the address of each source |

## The files

| File | What it does |
|---|---|
| `chatbot.py`, `topics.py` | the website |
| `search.py`, `reranker.py` | find the verses |
| `answer.py` | write and check the answer |
| `build_database.py`, `add_commentaries.py` | build the database (one time) |
| `index.html`, `quran_ar.js`, `quran_en.js`, `bible_en.js`, `explain_*.js` | the online website |
| `final_test.py`, `check_results.py` | run the final test again, count the results again |
| `answers_final_marked.csv` | the final test, for the page *Our system / Qwen* |
| `reviewer_marks.csv`, `ANNOTATION_GUIDE.md` | the marks of the two reviewers, and the rules for the marks |

