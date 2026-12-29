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
| `answers_final_marked.csv` | the final test, for the page *Our system / Qwen* |

