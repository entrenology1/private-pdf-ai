# Private PDF AI 🧠

Ask questions about your own PDFs and get answers with the file and page they came from. Everything runs on your laptop, so your documents never leave your computer.

This is the code for the free Entrenology guide **"Build Your Own Private AI That Searches Your PDFs Offline"**.

## How it works

There are two helpers.

📚 **The librarian** (`brain.py`) reads every page of your PDFs once and builds an index. When you ask a question, it finds the 5 best pages in a few milliseconds.

✍️ **The writer** is a free Llama model running on your laptop through [Ollama](https://ollama.com). It reads only those 5 pages and answers, citing its sources.

## Setup

**1. Install the Python libraries**

```bash
pip install -r requirements.txt
```

**2. Install Ollama and download the model** (about 2 GB, one time)

Download Ollama from [ollama.com](https://ollama.com), open it, then run:

```bash
ollama pull llama3.2
```

**3. Put your PDFs in a folder called `pdfs`**

```
private-pdf-ai/
├── brain.py
└── pdfs/
    ├── handbook.pdf
    └── manual.pdf
```

## Use it

Build the index once (run it again whenever you add PDFs):

```bash
python brain.py index pdfs
```

```
Indexed 2 PDFs, 5 pages, 5 pieces -> index.pkl
```

Ask anything:

```bash
python brain.py ask "how many days of holiday do I get"
```

```
Found 2 pages in 13.3 ms:
  [1] employee-handbook.pdf, page 2  (score 0.38)
  [2] employee-handbook.pdf, page 3  (score 0.10)

You get 25 days of paid holiday per year, plus bank holidays [1].
```

If Ollama isn't running, you still get the matching pages and the best page's text, so search works on its own.

## Good to know

- **Scanned PDFs** (photos of paper) have no text inside, so they need OCR first.
- **Want a different model?** Set `OLLAMA_MODEL`, for example `OLLAMA_MODEL=mistral python brain.py ask "..."`.
- **Search uses keywords** (TF-IDF), so it's fast and needs no internet. Questions that use the same words as your documents work best.
- `index.pkl` is created by the program and stays on your computer. It's in `.gitignore`, so it never gets uploaded.

## Want to go further?

This project is one chapter of **Build With AI: From Zero to Autonomous AI**, a 188-page book with 8 tested projects, from your first line of Python to AI agents that work on their own.

👉 [entrenology.gumroad.com/l/buildwithai](https://entrenology.gumroad.com/l/buildwithai)

Made by [@entrenology](https://instagram.com/entrenology)
