"""Private PDF AI: search your own PDFs offline and let a local AI answer with sources.

Two helpers, exactly like in the guide:
  - the librarian (this file) reads every page once, builds an index, and finds the best pages
  - the writer (a local Llama model running in Ollama) reads only those pages and answers

Usage:
  python brain.py index pdfs           # step 5: build the index from a folder of PDFs
  python brain.py ask "your question"   # steps 6 and 7: search, then answer with sources
"""
import json
import os
import pickle
import sys
import time
import urllib.request
from pathlib import Path

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

INDEX_FILE = "index.pkl"
CHUNK_WORDS = 200       # step 4: size of each small piece
OVERLAP_WORDS = 40      # pieces overlap so a sentence is never cut in half
TOP_K = 5               # the writer reads only the 5 best pieces
MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")


def read_pages(folder):
    """Step 3: read the words out of every page of every PDF."""
    pages = []
    for pdf in sorted(Path(folder).glob("**/*.pdf")):
        try:
            reader = PdfReader(pdf)
        except Exception as error:  # a broken PDF should not stop the others
            print(f"  skipped {pdf.name}: {error}")
            continue
        for number, page in enumerate(reader.pages, start=1):
            text = " ".join((page.extract_text() or "").split())
            if text:
                pages.append({"file": pdf.name, "page": number, "text": text})
    return pages


def chunk(pages):
    """Step 4: cut every page into small overlapping pieces."""
    pieces = []
    step = CHUNK_WORDS - OVERLAP_WORDS
    for p in pages:
        words = p["text"].split()
        for start in range(0, max(len(words), 1), step):
            piece = " ".join(words[start:start + CHUNK_WORDS])
            if piece:
                pieces.append({"file": p["file"], "page": p["page"], "text": piece})
            if start + CHUNK_WORDS >= len(words):
                break
    return pieces


def build_index(folder):
    """Step 5: build the index once and save it to disk."""
    if not Path(folder).is_dir():
        Path(folder).mkdir(parents=True)
        sys.exit(f"Created the folder '{folder}'. Put your PDFs inside it and run this again.")
    pages = read_pages(folder)
    if not pages:
        sys.exit(f"No readable PDF pages found in '{folder}'. Scanned PDFs need OCR first.")
    pieces = chunk(pages)
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    matrix = vectorizer.fit_transform(p["text"] for p in pieces)
    with open(INDEX_FILE, "wb") as f:
        pickle.dump({"vectorizer": vectorizer, "matrix": matrix, "pieces": pieces}, f)
    files = len({p["file"] for p in pages})
    print(f"Indexed {files} PDFs, {len(pages)} pages, {len(pieces)} pieces -> {INDEX_FILE}")


def search(question, index):
    """Step 6: find the best pieces for a question."""
    scores = linear_kernel(index["vectorizer"].transform([question]), index["matrix"]).ravel()
    best = scores.argsort()[::-1][:TOP_K]
    return [(float(scores[i]), index["pieces"][i]) for i in best if scores[i] > 0]


def ask_local_ai(question, hits):
    """Step 7: the local AI answers using only the pages we found."""
    sources = "\n\n".join(f"[{n}] ({h['file']}, page {h['page']})\n{h['text']}"
                          for n, (_, h) in enumerate(hits, start=1))
    prompt = ("Answer the question using ONLY the sources below. "
              "Cite sources like [1]. If the answer is not in the sources, say you don't know.\n\n"
              f"Sources:\n{sources}\n\nQuestion: {question}\nAnswer:")
    body = json.dumps({"model": MODEL, "prompt": prompt, "stream": False}).encode()
    request = urllib.request.Request(OLLAMA_URL, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=300) as response:
        return json.loads(response.read())["response"].strip()


def ask(question):
    if not Path(INDEX_FILE).exists():
        sys.exit("No index yet. Run: python brain.py index pdfs")
    with open(INDEX_FILE, "rb") as f:
        index = pickle.load(f)
    start = time.perf_counter()
    hits = search(question, index)
    ms = (time.perf_counter() - start) * 1000
    if not hits:
        print("No page in your PDFs matches that question.")
        return
    print(f"Found {len(hits)} pages in {ms:.1f} ms:")
    for n, (score, h) in enumerate(hits, start=1):
        print(f"  [{n}] {h['file']}, page {h['page']}  (score {score:.2f})")
    try:
        print("\n" + ask_local_ai(question, hits))
    except Exception:
        print(f"\nThe local AI is not running, so here is the best page instead.\n"
              f"(Start Ollama and run: ollama pull {MODEL})\n\n{hits[0][1]['text'][:600]}...")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "index":
        build_index(sys.argv[2])
    elif len(sys.argv) >= 3 and sys.argv[1] == "ask":
        ask(" ".join(sys.argv[2:]))
    else:
        print(__doc__)
