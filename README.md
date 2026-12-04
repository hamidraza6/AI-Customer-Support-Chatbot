# Gemini RAG Customer Support Chatbot (Flask)

A Flask web app for the LangChain RAG customer-support assistant. It uses Gemini embeddings, a FAISS vector store, and Gemini chat model responses.

## Features
- Browser-based chat interface
- Flask `/chat` endpoint
- Retrieval-Augmented Generation (RAG) with FAISS
- Gemini embeddings: `gemini-embedding-001`
- Gemini chat model: `gemini-3.5-flash-lite`
- API key loaded from `.env` (never commit your real key)

## 1. Clone / open the project

```bash
git clone YOUR_REPOSITORY_URL
cd gemini-customer-support-flask
```

Or use the project folder directly after extracting the ZIP.

## 2. Create a virtual environment

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 3. Install packages

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Configure Gemini API key

Copy `.env.example` to `.env` and add your key:

```env
GOOGLE_API_KEY=your_real_gemini_api_key
```

Do not upload `.env` to GitHub.

## 5. Run the Flask app

```bash
python app.py
```

Open http://127.0.0.1:5000

## 6. Push to GitHub

Create an empty repository on GitHub, then run these commands from this project directory:

```bash
git init
git add .
git commit -m "Build Gemini RAG customer support Flask app"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Replace the remote URL with your own repository URL. GitHub authentication may prompt you to sign in.

## Customize the knowledge base

Edit `support_docs` in `app.py`. Replace the sample return, shipping, cancellation, payment, and contact policies with verified company information. Delete `customer_support_faiss/` after changing documents so the vector index is rebuilt on the next startup.
