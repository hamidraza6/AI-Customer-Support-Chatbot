import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Load GOOGLE_API_KEY from the local .env file.
load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    raise RuntimeError(
        "GOOGLE_API_KEY is missing. Create a .env file using .env.example."
    )

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
FAISS_DIR = BASE_DIR / "customer_support_faiss"

# Knowledge base: keep these policies accurate for your own company.
support_docs = [
    Document(page_content=(
        "Our company offers a 30-day return policy. Customers can return "
        "unused products within 30 days of purchase. Products must be in "
        "their original packaging."
    )),
    Document(page_content=(
        "Customers can contact our support team through support@company.com. "
        "Our customer support team operates Monday to Friday, 9 AM to 5 PM."
    )),
    Document(page_content=(
        "Standard shipping takes 3 to 5 business days. Express shipping takes "
        "1 to 2 business days. Free shipping is available on orders above $100."
    )),
    Document(page_content=(
        "Customers can cancel an order before it is shipped. Once an order "
        "has been shipped, cancellation is not possible."
    )),
    Document(page_content=(
        "Payments are accepted through credit cards, debit cards, and PayPal. "
        "All payments are processed securely."
    )),
]

# Gemini embeddings are used for indexing and retrieval.
embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")

# Load the saved FAISS index if available; otherwise create it from the docs.
if FAISS_DIR.exists():
    vectorstore = FAISS.load_local(
        str(FAISS_DIR),
        embeddings,
        allow_dangerous_deserialization=True,  # Only load an index you created/trust.
    )
else:
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    split_docs = splitter.split_documents(support_docs)
    vectorstore = FAISS.from_documents(split_docs, embeddings)
    vectorstore.save_local(str(FAISS_DIR))

retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

# Model name follows the availability message returned by your Gemini API.
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

prompt = ChatPromptTemplate.from_template("""
You are a professional Customer Support AI Agent.
Answer the customer using only the supplied context.
Do not invent company policies. If the context does not contain the answer,
politely say that the information is unavailable and suggest contacting support.
Keep the answer professional, clear, and concise.

Context:
{context}

Customer question:
{question}

Answer:
""")

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

support_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/chat")
def chat():
    data = request.get_json(silent=True) or {}
    question = (data.get("message") or "").strip()

    if not question:
        return jsonify({"error": "Please enter a question."}), 400

    try:
        answer = support_chain.invoke(question)
        return jsonify({"answer": answer})
    except Exception:
        app.logger.exception("Chat request failed")
        return jsonify({
            "error": "The chatbot could not generate a response. Check the server logs and Gemini API configuration."
        }), 500

@app.get("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    # Local development only. For deployment, use the Procfile/gunicorn command.
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", 5000)), debug=True)
