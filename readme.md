# RAG-Based AI Onboarding Chatbot

An AI-powered onboarding assistant that answers employee questions using a company's own policy documents. Built with a Retrieval-Augmented Generation (RAG) pipeline, so answers are grounded in the actual uploaded document rather than the LLM's general knowledge.

🔗 **Live Demo:** https://company-policy-bot.streamlit.app/

🔗 **GitHub:** https://github.com/KhushiKumari27X/ai-onboarding-assistant-rags

## Demo

### Chat Interface

![Chat Interface](assets/main.png)

---

### Employee Context + Personalized Response

![Employee Context](assets/side.png)

---

### LangSmith Tracing

![LangSmith](assets/LangSmith.png)

## Problem it solves

New employees often spend hours digging through scattered HR documents to find basic policy answers. This assistant lets an organization upload its own policy PDF and get instant, personalized, accurate answers — reducing onboarding friction and preventing incorrect, hallucinated answers to compliance-sensitive questions.

## Architecture

![Architecture](assets/Architecture.png)

1. User uploads a company policy PDF via the sidebar
2. The document is chunked and converted into embeddings (Hugging Face `all-MiniLM-L6-v2`, runs locally, no external API cost)
3. Embeddings are stored in a local ChromaDB vector store, isolated per session
4. When a user asks a question, the most relevant chunks are retrieved and passed to the LLM (Groq, `llama-3.3-70b-versatile`) along with the employee's context
5. The assistant responds with an answer grounded in the retrieved policy text, personalized to the employee's role and department
6. Every step is traced via LangSmith for latency, token usage, and cost monitoring

7. User Query → Retriever (ChromaDB) → Prompt (system + employee context + retrieved policy) → LLM (Groq) → Response

8. ## Tech stack

- **LangChain** — orchestration of the RAG pipeline
- **ChromaDB** — vector store for policy document embeddings
- **Hugging Face Sentence Transformers** — free, local embeddings
- **Groq (Llama 3.3 70B)** — LLM for response generation
- **Streamlit** — chat interface and file upload UI
- **LangSmith** — tracing, latency, and token/cost monitoring
- **Faker** — synthetic employee data generation for demo purposes

## Features

- Upload any company policy PDF and get a working assistant instantly
- Personalized responses based on employee role, department, and supervisor
- Conversation memory across a session
- Grounded answers — the assistant explicitly says when information isn't in the uploaded document, rather than guessing
- Full observability via LangSmith (latency, token usage, cost per query)


Upload a company policy PDF in the sidebar and start asking questions. A sample policy document (`data/sample_company_policy.pdf`) is included for quick testing

## Known limitations / future improvements

- Personalization phrasing repeats the employee's full name at the start of nearly every response — could be varied for a more natural conversational feel
- If the uploaded PDF lacks a specific policy (e.g. leave policy), the assistant correctly says so rather than hallucinating, but doesn't yet suggest a fallback data source
- Currently single-document per session; a future version could support querying across multiple uploaded documents
- No streaming response yet (uses a single blocking LLM call) — could be added for a more responsive feel on longer answers

