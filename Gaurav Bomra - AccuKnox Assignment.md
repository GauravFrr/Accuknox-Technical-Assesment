# Gaurav Bomra - AccuKnox AI Security Engineer (Trainee) Assignment

Email: gauravdevxd@gmail.com | Phone: +91 9350661422 | GitHub: github.com/GauravFrr | LinkedIn: linkedin.com/in/gauravstack

## Problem Statement 1

All three scripts are in one repo: github.com/GauravFrr/accuknox-assignment. The README there explains how to run them.

### 1. API data retrieval and storage (books.py)

I used the Open Library search API because it is free and needs no key. The script asks for 20 books about "python", picks the title, first author and first publish year, and saves them in a SQLite table called `books`. The table has a UNIQUE rule on title and author, and I insert with INSERT OR IGNORE, so if I run the script twice I don't get duplicate rows. At the end it prints all the books sorted by year.

Assumptions: internet is on, only the first author is stored, and a book with no year gets a NULL year.

### 2. Data processing and visualization (scores.py)

There is no standard public API for student scores, so I made one. I kept a `scores.json` file in my GitHub repo and use its raw link as the API. The script fetches the list, finds the average with sum divided by count, and draws a bar chart with a dotted line at the average. The chart is saved as `scores.png`. If the API can't be reached, it prints a message and uses a small sample list so the script doesn't crash.

### 3. CSV import to a database (import_csv.py)

The script reads `users.csv` (name, email) with csv.DictReader, strips spaces, lowercases the email, and inserts everything into a SQLite table called `users`. Email is UNIQUE, so repeated emails are skipped. It prints how many rows went in out of the total. My test file has one duplicate row on purpose, so it prints 2 of 3.

All SQL queries use `?` placeholders. I never put user values directly into the query string, because that is how SQL injection happens.

### 4. Most complex Python code

Agent Orchestration System: github.com/GauravFrr/agent-orchestration

It is a multi-agent system with tool calling, memory, a human-in-the-loop approval step and OpenTelemetry tracing. It took 6 phases to build and CI is green. The hard part was keeping several agents and tool calls traceable, so when something broke I could see which step caused it.

### 5. Most complex database code

LLM Gateway: github.com/GauravFrr/llm_gateway

LLM Gateway is a proxy in front of several LLM providers (Gemini, Claude, Groq, Ollama). It keeps rate limits and budgets in Redis with a Lua token-bucket script, uses PostgreSQL as its database, and uses a Redis circuit breaker to switch to a fallback provider. The hard part was making the Lua script, the Redis state and the Postgres data agree when many requests come at once. A Lua bug had silently turned rate limiting off, and a connection pool of 5 was queuing requests under 50 users, so I raised it to 50.

## Assignment 2

### 1. Self rating

| Area | Rating | Why |
| --- | --- | --- |
| LLM | A | I build with LLM APIs (Gemini, Claude, Groq) every day, and I have built RAG, agents and a gateway. |
| AI | A | I can build AI applications end to end on my own. |
| ML | B | I know the basics and can use ready models, but I would want guidance for training and tuning my own. |
| Deep Learning | B | I understand how neural networks work at a basic level, but I have not trained large models from scratch. |

I gave B for ML and DL because I want to be honest about it. I am still learning these two.

### 2. Key parts of an LLM chatbot

High level flow: User, API, input checks, retrieval, LLM, output checks, User.

1. **API layer.** A backend (I use FastAPI) receives the message. It handles login, rate limits and streaming the answer back.
2. **Orchestration.** This part builds the prompt: system instructions, chat history, retrieved text, and the user question. It also decides if the model should call a tool.
3. **Memory.** Short term memory is the last few messages. Long term memory is a vector store with older info. Since the model forgets everything between calls, the history has to be sent every time.
4. **Retrieval (RAG).** Documents are split into chunks, turned into embeddings and stored. For a question, I search with both keywords and vectors, rerank the top results, and put the best chunks in the prompt. This lets the bot answer from my own data and reduces made up answers.
5. **LLM layer.** The model call itself. In production I add retries, a fallback model if one provider fails, and caching for repeated questions.
6. **Guardrails.** Check the input for prompt injection and sensitive data like emails or keys. Check the output before it reaches the user. For a security company this part matters a lot, because a chatbot with tools can be tricked into leaking data or running something it shouldn't.
7. **Logging and evaluation.** Store traces, token use, cost and latency. Keep a small test set of questions with known answers, so when I change a prompt or a model I can see if it got better or worse.

I built a small terminal chatbot for this assignment (chat.py in the repo). It has the loop, the history window and the LLM call with streaming. The other parts above are what I would add for production.

### 3. Vector databases

An embedding model turns text into a list of numbers (a vector). Texts with similar meaning end up close to each other. A vector database stores these vectors and finds the closest ones to a query quickly. Comparing the query with every vector works for small data, but it gets slow. So vector databases use approximate nearest neighbor indexes like HNSW or IVF. They give up a little accuracy for a big gain in speed. Most also let you filter by metadata, for example only documents from one team.

**My problem:** a search assistant for a security team's internal documents (policies, incident reports, runbooks). About 200,000 chunks. Users must be able to filter by team and date, and some documents are restricted.

**My choice: pgvector (PostgreSQL).**

- Metadata filters, joins and access rules are normal SQL. Restricted documents can use the same permission logic as the rest of the app.
- One database for everything, so less to run and less to secure.
- It supports HNSW indexes, and 200k vectors is easy for it.
- I used pgvector with an HNSW index in MemoryOS, so I know how it behaves.

**Where it would not be my pick:** if the data grows to tens of millions of vectors or the query load gets very high, I would look at Qdrant or Milvus. They are built only for vectors and scale better. For this problem that would be extra work with no real gain.

## Assignment 3

Project: Retryv - github.com/GauravFrr/Retryv

Why it is hard:

1. Plain vector search missed exact match questions, so I had to combine BM25 and vector search and add a cross-encoder reranker.
2. To know if it worked, I had to build my own test set and measure every change. Recall went from 23% to 84%.
3. Chunking, fusion and reranking all pull in different directions on speed, accuracy and cost, so fixing one thing often broke another.