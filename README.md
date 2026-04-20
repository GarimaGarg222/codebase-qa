# 🔍 Codebase Q&A Agent

> Ask anything about any GitHub codebase in plain English. Built with GPT-4o + ChromaDB + Streamlit.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![OpenAI](https://img.shields.io/badge/LLM-GPT--4o-green)
![ChromaDB](https://img.shields.io/badge/VectorDB-ChromaDB-orange)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red)

---

## 🚀 What it does

You point it at any GitHub repository → it reads all the code → you can **chat with the codebase in plain English**.

**Example questions you can ask:**
- "How does user authentication work?"
- "Where is the database connection initialized?"
- "What happens when an API request fails?"
- "Which file should I edit to add a new route?"

It answers with **exact file names, line numbers, and explanations** — like a senior dev who has read every line.

---

## 🏗️ Architecture

```
GitHub Repo
     ↓
Clone + Read Files (Python, JS, TS, Java)
     ↓
AST-based Smart Chunking (by function/class)
     ↓
Embed with text-embedding-3-small (OpenAI)
     ↓
Store in ChromaDB (local vector database)
     ↓
User asks question in plain English
     ↓
Semantic search → retrieve top-k relevant chunks
     ↓
GPT-4o generates answer with file references
     ↓
Streamlit UI displays answer + source code
```

---

## ⚙️ Setup

### 1. Clone this project
```bash
git clone <your-repo-url>
cd codebase-qa
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up API Key
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### 5. Run the app
```bash
streamlit run app.py
```

---

## 📁 Project Structure

```
codebase-qa/
│
├── src/
│   ├── ingestion/
│   │   ├── clone_repo.py      # Clone GitHub repo + collect files
│   │   ├── chunk_code.py      # AST-based smart chunking
│   │   └── embed_store.py     # Embed chunks + store in ChromaDB
│   │
│   ├── retrieval/
│   │   └── retriever.py       # Semantic search over ChromaDB
│   │
│   ├── generation/
│   │   └── answer.py          # GPT-4o answer generation
│   │
│   └── evaluation/
│       └── ragas_eval.py      # RAG quality evaluation
│
├── app.py                     # Streamlit frontend
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🧠 Key Technical Decisions

### AST-based Chunking (Your Secret Weapon 🔥)
Most RAG projects chunk by character count. We chunk by **Abstract Syntax Tree** — meaning each chunk is a complete function or class. This gives:
- Better semantic coherence
- More accurate retrieval
- Cleaner context for the LLM

### Multi-language Support
- **Python** → `ast` module (native, precise)
- **JavaScript/TypeScript** → regex patterns (function/class/arrow fn)
- **Java** → regex patterns (methods/classes)

### Persistent ChromaDB
Data is stored to disk so you don't re-index on every run.

---

## 🧪 Evaluation

The app includes a built-in evaluation suite that measures:
- **Avg Relevance Score** — how semantically similar retrieved chunks are to queries
- **File Reference Rate** — how often answers correctly cite source files
- **Source Coverage** — avg number of sources retrieved per query

Click "Run RAGAS Eval" in the sidebar to evaluate your indexed repo.

---

## 💡 Interview Tips

When demoing this project:
1. Index the interviewer's company's open-source repo live
2. Ask "How does X work?" about something they care about
3. Highlight AST-based chunking vs naive character splitting
4. Show the evaluation metrics — almost nobody does this

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| LLM | GPT-4o |
| Embeddings | text-embedding-3-small |
| Vector DB | ChromaDB (persistent) |
| Chunking | AST (Python) + Regex (JS, Java) |
| Frontend | Streamlit |
| Evaluation | Custom RAGAS-style metrics |

---

## 📈 Future Improvements

- [ ] Add reranking (Cohere Rerank API)
- [ ] Support more languages (Go, Rust, C++)
- [ ] GitHub Actions integration
- [ ] Slack bot interface
- [ ] Export answers as documentation

---

Built with ❤️ for placement interviews
