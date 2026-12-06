# Private PDF AI 🧠

Ask questions about your own PDFs and get answers with the file and page they came from. Everything runs on your laptop, so your documents never leave your computer.

This is the code for the free Entrenology guide **"Build Your Own Private AI That Searches Your PDFs Offline"**.

## How it works

There are two helpers.

📚 **The librarian** (`brain.py`) reads every page of your PDFs once and builds an index. When you ask a question, it finds the 5 best pages in a few milliseconds.

✍️ **The writer** is a free Llama model running on your laptop through [Ollama](https://ollama.com). It reads only those 5 pages and answers, citing its sources.

## What you need

- **Python 3.10 or newer** ([python.org/downloads](https://www.python.org/downloads/))
- **Ollama** ([ollama.com/download](https://ollama.com/download))
- About **3 GB of free disk space** for the AI model
- A few PDFs that contain real text (not scanned photos of paper)

Pick your computer below and follow the steps in order:

- [🪟 Windows](#-windows-step-by-step)
- [🍎 macOS](#-macos-step-by-step)
- [🐧 Linux](#-linux-step-by-step)

Type each command on its own line and press **Enter** after it.

---

## 🪟 Windows, step by step

**1. Install Python.** Download it from [python.org/downloads](https://www.python.org/downloads/) and run the installer. On the first screen, tick **"Add python.exe to PATH"** before you click Install. If you skip this box, Windows won't find Python later.

**2. Download this project.** At the top of this page, click the green **Code** button, then **Download ZIP**. Right-click the ZIP in your Downloads folder, choose **Extract All…**, and extract it to your **Desktop**. You now have two things: the ZIP and a normal folder called `private-pdf-ai-main`. From now on, use only the folder. You can delete the ZIP.

**3. Open PowerShell inside the project folder.** Press the Windows key, type `powershell`, and open **Windows PowerShell**. Then type:

```powershell
cd $HOME\Desktop\private-pdf-ai-main
```

The line before your cursor should now end with `private-pdf-ai-main>`.

**4. Install the Python libraries.**

```powershell
pip install -r requirements.txt
```

Wait until you see `Successfully installed`. A note saying a new release of pip is available is fine, you can ignore it.

**5. Install Ollama.** Download `OllamaSetup.exe` from [ollama.com/download](https://ollama.com/download), double-click it and click **Install**. When it's done, a small llama icon appears near the clock at the bottom right. That means Ollama is running.

**6. Close PowerShell and open a new one.** This step matters. A PowerShell window that was open before you installed Ollama doesn't know Ollama exists, and it will keep saying `ollama is not recognized`. Close it, open a fresh one, and go back into the folder:

```powershell
cd $HOME\Desktop\private-pdf-ai-main
ollama --version
```

If you see a version number, Ollama is ready.

**7. Download the AI model** (about 2 GB, one time only):

```powershell
ollama pull llama3.2
```

Wait until it says `success`.

**8. Create the `pdfs` folder and add your PDFs.**

```powershell
mkdir pdfs
explorer pdfs
```

The second command opens the folder in File Explorer. Copy one or two PDFs into it.

**9. Build the index and ask your first question.**

```powershell
python brain.py index pdfs
python brain.py ask "What is this document about?"
```

Keep your question inside the quotation marks. The first answer can take 1 to 3 minutes on a normal laptop while the model loads into memory. Don't close the window, the next questions are faster.

---

## 🍎 macOS, step by step

**1. Install Python.** Open **Terminal** (press `Cmd + Space`, type `terminal`, press Enter) and check whether you already have it:

```bash
python3 --version
```

If you see `Python 3.10` or newer, skip ahead. If not, download the macOS installer from [python.org/downloads](https://www.python.org/downloads/) and run it.

**2. Download this project.** Click the green **Code** button at the top of this page, then **Download ZIP**. Safari unzips it for you, so you'll find a folder called `private-pdf-ai-main` in your **Downloads** folder. If you only see the ZIP, double-click it.

**3. Go into the project folder in Terminal.**

```bash
cd ~/Downloads/private-pdf-ai-main
```

**4. Create a virtual environment and install the libraries.** A virtual environment is a private box for this project's libraries, so they don't mix with the rest of your Mac.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Your Terminal line now starts with `(.venv)`. Every time you open a new Terminal to use this project, run `cd ~/Downloads/private-pdf-ai-main` and `source .venv/bin/activate` again.

**5. Install Ollama.** Download it from [ollama.com/download](https://ollama.com/download), open the file, drag **Ollama** into **Applications**, then open it from Applications. A llama icon appears in the menu bar at the top of the screen. That means it's running.

**6. Check Ollama and download the model** (about 2 GB, one time only). If Terminal says `command not found: ollama`, close Terminal, open a new one, and repeat step 3 and the `source` line from step 4 first.

```bash
ollama --version
ollama pull llama3.2
```

Wait until it says `success`.

**7. Create the `pdfs` folder and add your PDFs.**

```bash
mkdir pdfs
open pdfs
```

The second command opens the folder in Finder. Copy one or two PDFs into it.

**8. Build the index and ask your first question.**

```bash
python brain.py index pdfs
python brain.py ask "What is this document about?"
```

The first answer can take a minute while the model loads. On Apple Silicon Macs (M1 and newer) it's usually quick.

---

## 🐧 Linux, step by step

These commands are for Ubuntu and Debian. On other distributions, use your own package manager for step 1.

**1. Install Python and the tools you need.**

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git curl
```

**2. Download this project.**

```bash
cd ~
git clone https://github.com/entrenology1/private-pdf-ai.git
cd private-pdf-ai
```

No git? Click **Code → Download ZIP** on this page, then run `unzip ~/Downloads/private-pdf-ai-main.zip -d ~` and `cd ~/private-pdf-ai-main` instead.

**3. Create a virtual environment and install the libraries.** Newer Ubuntu versions block `pip install` outside a virtual environment, so this step avoids the `externally-managed-environment` error.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Each time you open a new terminal for this project, go back into the folder and run `source .venv/bin/activate` again.

**4. Install Ollama.**

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

The installer sets Ollama up as a background service, so it starts on its own. If a later step says the local AI is not running, open a second terminal, run `ollama serve`, and leave that window open.

**5. Download the model** (about 2 GB, one time only):

```bash
ollama pull llama3.2
```

**6. Create the `pdfs` folder and add your PDFs.**

```bash
mkdir pdfs
xdg-open pdfs
```

Copy one or two PDFs into the folder that opens, or copy them from the terminal, for example `cp ~/Documents/report.pdf pdfs/`.

**7. Build the index and ask your first question.**

```bash
python brain.py index pdfs
python brain.py ask "What is this document about?"
```

---

## What you should see

```
reading 1 PDFs ...
read 1 PDFs in 2.1 s
-> 713 searchable pieces
index built in 0.1 s
```

```
index loaded in 0.01 s
searched 713 pieces in 1 ms
  [1] my-book.pdf, page 286
  [2] my-book.pdf, page 122
  ...

ANSWER:
...
```

The answer uses numbers like `[1]` that point to the page it came from. Run `python brain.py index pdfs` again whenever you add new PDFs.

Two more commands help you look inside:

```
python brain.py peek pdfs/my-book.pdf     # the pieces the program reads from one PDF
python brain.py search "two or three words"   # search only, no AI
```

If Ollama isn't running, you still get the matching passages, so search works on its own.

## If something goes wrong

| What you see | What it means and how to fix it |
|---|---|
| `ollama is not recognized` (Windows) or `command not found: ollama` (Mac/Linux) | Ollama isn't installed yet, or your terminal was open before you installed it. Install Ollama, then close the terminal and open a new one. |
| `python is not recognized` (Windows) | Python isn't on your PATH. Use `py` instead of `python` (for example `py brain.py index pdfs` and `py -m pip install -r requirements.txt`), or reinstall Python with **"Add python.exe to PATH"** ticked. |
| `externally-managed-environment` (Mac/Linux) | You're installing outside a virtual environment. Run the `python3 -m venv .venv` and `source .venv/bin/activate` lines first. |
| `No such file or directory: 'brain.py'` | You're not inside the project folder. Use `cd` to go into `private-pdf-ai-main` first. |
| `Created the folder 'pdfs'. Put your PDFs inside it and run this again.` | The `pdfs` folder didn't exist, so the program made it for you. Copy your PDFs in and run the index command again. |
| `No PDFs found in 'pdfs'` | The folder is empty. Copy some PDFs into it. |
| `-> 0 searchable pieces` or `No real text found` | Your PDFs are scanned photos of paper, so there's no text inside. Run them through a free OCR tool such as OCRmyPDF first. |
| `No index yet` | Run `python brain.py index pdfs` before asking questions. |
| `Ollama is not running, or the model is missing.` | Open Ollama (llama icon visible), run `ollama pull llama3.2`, and ask again. |
| `Nothing in your PDFs matches that.` | None of your question's words appear in your PDFs. Rephrase it using words from the document, in the same language. |
| Nothing happens after the list of pages | The model is writing the answer. On laptops without a strong graphics card the first answer can take a few minutes. Wait. |

## Good to know

- **Ask in the language of your PDFs.** Search uses keywords (BM25, the classic search-engine formula), so questions that use the same words as your documents work best. It's fast and needs no internet.
- **Want a different model?** Set `OLLAMA_MODEL`. On Mac or Linux: `OLLAMA_MODEL=mistral python brain.py ask "..."`. On Windows PowerShell, run `$env:OLLAMA_MODEL="mistral"` first, then ask your question in the same window.
- **Slow laptop?** Try the smaller model: `ollama pull llama3.2:1b`, then set `OLLAMA_MODEL` to `llama3.2:1b` the same way.
- `brain_index.pkl` is created by the program and stays on your computer. It's in `.gitignore`, so it never gets uploaded.

## Want to go further?

This project is one chapter of **Build With AI: From Zero to Autonomous AI**, a 188-page book with 8 tested projects, from your first line of Python to AI agents that work on their own.

👉 [entrenology.gumroad.com/l/buildwithai](https://entrenology.gumroad.com/l/buildwithai)

Made by [@entrenology](https://instagram.com/entrenology)
