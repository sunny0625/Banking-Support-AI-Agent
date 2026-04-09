# 🏦 GenAI Banking Support Agent

An end-to-end **GenAI-powered banking assistant** that integrates security, AI intelligence, and real-world banking workflows.

---

## 🚀 Features

* 🔐 **PII Masking** – Protects sensitive user data (Aadhaar, PAN, account numbers)
* 🚨 **Fraud Detection** – Detects malicious or suspicious queries
* 🧠 **GPT-4o Intent Classification** – Identifies user intent, entities, and risk level
* 🔑 **MFA (OTP Verification)** – Adds security for high-risk operations
* 📚 **RAG (Retrieval-Augmented Generation)** – Answers queries using banking FAQs
* 🏦 **Mock Banking APIs** – Simulates real banking operations
* 🔄 **Session Management** – Tracks conversation history and attempts
* 🌐 **FastAPI Backend** – Production-ready API system

---

## 🧠 System Architecture

```
User Request
     ↓
FastAPI API Layer
     ↓
Orchestrator
 ├── PII Masking
 ├── Fraud Detection
 ├── Intent Classification (GPT-4o)
 ├── MFA (OTP)
 ├── RAG Retrieval (Pinecone)
 └── Banking APIs
     ↓
Response Generator (GPT-4o)
     ↓
User Response
```

---

## 🛠️ Tech Stack

* **Python 3.11**
* **FastAPI**
* **OpenAI GPT-4o**
* **Pinecone (Vector DB)**
* **AsyncIO**
* **Regex (PII detection)**

---

## ⚙️ Setup Instructions

### 1️⃣ Clone Repository

```bash
git clone https://github.com/your-username/banking-support-agent.git
cd banking-support-agent
```

---

### 2️⃣ Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # Mac/Linux
# venv\Scripts\activate   # Windows
```

---

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 4️⃣ Setup Environment Variables

Create `.env` file:

```env
OPENAI_API_KEY=your-openai-key
PINECONE_API_KEY=your-pinecone-key
PINECONE_INDEX_NAME=banking-support-faq
REDIS_URL=redis://localhost:6379
JWT_SECRET_KEY=your-secret
APP_ENV=development
```

---

### 5️⃣ Ingest Knowledge Base (RAG)

```bash
python -m scripts.ingest_banking_faqs
```

---

### 6️⃣ Run Server

```bash
uvicorn app.main:app --reload --port 8000
```

---

### 7️⃣ API Docs

Open:

```
http://127.0.0.1:8000/docs
```

---

## 🧪 Example API Request

### POST `/api/v1/chat`

```json
{
  "session_id": "test-session",
  "message": "What is the minimum balance?"
}
```

---

## 🔐 Security Features

* Masks sensitive data before sending to LLM
* Detects fraud patterns (OTP scams, phishing)
* Enforces MFA for high-risk operations

---

## 📚 RAG Implementation

* Uses OpenAI embeddings (`text-embedding-3-small`)
* Stores vectors in Pinecone
* Retrieves top relevant chunks for grounded responses

---

## 📈 Future Improvements

* Redis-based session storage
* Real banking API integration
* UI frontend (React)
* Deployment on AWS / Docker

---

## 👨‍💻 Author

**Sukhbir Singh**
B.Tech CSE | GenAI & Full Stack Developer

---

## ⭐ If you like this project, give it a star!
