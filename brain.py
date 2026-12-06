"""Private PDF AI: search your own PDFs offline and let a local AI answer with sources.

Two helpers, exactly like in the guide:
  - the librarian (this file) reads every page once, builds an index, and finds the best pages
  - the writer (a local Llama model running in Ollama) reads only those pages and answers

Usage:
  python brain.py index pdfs               # step 5: build the index from a folder of PDFs
  python brain.py peek pdfs/file.pdf       # step 4: see the pieces the program reads from one PDF
  python brain.py search "your words"      # step 6: search only, no AI
  python brain.py ask "your question"      # step 7: search, then the local AI answers with sources
"""
import sys, os, re, json, time, pickle
import urllib.request
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from pypdf import PdfReader
from sklearn.feature_extraction.text import CountVectorizer

INDEX = "brain_index.pkl"
CHUNK = 800      # characters in one piece
OVERLAP = 150    # characters shared with the next piece
MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")
OLLAMA = "http://localhost:11434/api/chat"


# STEP 3: read every page of one PDF
def read_pdf(path):
    pieces = []
    name = os.path.basename(path)
    try:
        pages = PdfReader(path).pages
    except Exception as e:
        print("  skipped", name, "->", e)
        return pieces
    for page_no, page in enumerate(pages, start=1):
        text = page.extract_text() or ""
        text = re.sub(r"\s+", " ", text).strip()
        # STEP 4: cut the page into overlapping pieces
        step = CHUNK - OVERLAP
        for start in range(0, len(text), step):
            piece = text[start:start + CHUNK]
            if len(piece) > 80:
                pieces.append((name, page_no, piece))
    return pieces


# STEP 5: build the index once (BM25)
def build_index(folder):
    if not os.path.isdir(folder):
        os.makedirs(folder)
        print(f"Created the folder '{folder}'. Put your PDFs inside it and run this again.")
        return
    t0 = time.time()
    files = [os.path.join(root, f)
             for root, _, names in os.walk(folder)
             for f in names if f.lower().endswith(".pdf")]
    if not files:
        print(f"No PDFs found in '{folder}'. Copy some PDFs into it and run this again.")
        return
    print(f"reading {len(files)} PDFs ...")
    with ProcessPoolExecutor() as pool:
        results = pool.map(read_pdf, files, chunksize=64)
        pieces = [p for r in results for p in r]
    t1 = time.time()
    print(f"read {len(files)} PDFs in {t1 - t0:.1f} s")
    print(f"-> {len(pieces)} searchable pieces")
    if not pieces:
        print("No real text found. Scanned PDFs need OCR first (for example OCRmyPDF).")
        return

    vec = CountVectorizer(stop_words="english")
    tf = vec.fit_transform(p[2] for p in pieces)
    tf = tf.tocsc().astype(np.float32)
    n = tf.shape[0]
    df = np.diff(tf.indptr)            # pieces that use each word
    idf = np.log(1 + (n - df + 0.5) / (df + 0.5))
    length = np.asarray(tf.sum(axis=1)).ravel()
    k1, b = 1.5, 0.75
    tf = tf.tocoo()
    norm = k1 * (1 - b + b * length[tf.row] / length.mean())
    tf.data = tf.data * (k1 + 1) / (tf.data + norm)
    tf.data = tf.data * idf[tf.col]
    index = {"vocab": vec.vocabulary_,
             "matrix": tf.tocsc(), "pieces": pieces}
    with open(INDEX, "wb") as f:
        pickle.dump(index, f)
    print(f"index built in {time.time() - t1:.1f} s")


# STEP 6: search in milliseconds
def search(question, k=5):
    if not os.path.exists(INDEX):
        sys.exit("No index yet. Run: python brain.py index pdfs")
    t0 = time.time()
    with open(INDEX, "rb") as f:
        idx = pickle.load(f)
    t1 = time.time()
    words = re.findall(r"\w\w+", question.lower())
    cols = [idx["vocab"][w] for w in words if w in idx["vocab"]]
    if not cols:
        return []
    scores = idx["matrix"][:, cols].sum(axis=1)
    scores = np.asarray(scores).ravel()
    best = np.argsort(-scores)[:k]
    ms = (time.time() - t1) * 1000
    print(f"index loaded in {t1 - t0:.2f} s")
    print(f"searched {len(idx['pieces'])} pieces in {ms:.0f} ms")
    return [idx["pieces"][i] + (float(scores[i]),)
            for i in best if scores[i] > 0]


# STEP 7: the local AI answers, only from those pages
RULE = ("Answer using ONLY the sources below. "
        "After every fact, cite the source like [2]. "
        "If the answer is not in the sources, "
        "say you don't know.")

def ask(question):
    hits = search(question)
    if not hits:
        print("Nothing in your PDFs matches that.")
        return
    sources = ""
    for i, (file, page, text, score) in enumerate(hits, 1):
        print(f"  [{i}] {file}, page {page}")
        sources += f"[{i}] ({file}, page {page}) {text}\n\n"
    prompt = f"{RULE}\n\nSOURCES:\n{sources}QUESTION: {question}"
    body = json.dumps({
        "model": MODEL, "stream": False,
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request(
        OLLAMA, body, {"Content-Type": "application/json"})
    try:
        reply = json.load(urllib.request.urlopen(req, timeout=300))
        print("\nANSWER:\n" + reply["message"]["content"])
    except OSError:
        print("\nOllama is not running, or the model is missing.")
        print(f"(Open Ollama, then run: ollama pull {MODEL})")
        print("Here are the best passages instead:")
        for i, (f, p, t, s) in enumerate(hits, 1):
            print(f"\n[{i}] {f}, page {p}\n{t[:400]}...")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    arg = " ".join(sys.argv[2:])
    if cmd == "index" and arg:
        build_index(arg)
    elif cmd == "ask" and arg:
        ask(arg)
    elif cmd == "search" and arg:
        for i, (f, p, t, s) in enumerate(search(arg, k=3), 1):
            print(f"[{i}] {f} p.{p}: {t[:24]}...")
    elif cmd == "peek" and arg:
        pieces = read_pdf(arg)
        print(f"{len(pieces)} pieces from {os.path.basename(arg)}")
        for f, p, t in pieces[:2]:
            print(f"page {p}: {t[:38]}...")
    else:
        print(__doc__)
