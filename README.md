# ⚛️ AtomicFlow AI

> The Next-Generation Agentic Workflow Engine. Build, visualize, and execute complex workflows using specialized, atomic AI skills.

## ✨ Features
| Feature | Description |
|---------|-------------|
| 🔬 Atomic Skills | 12 built-in, highly specialized AI skills for modular execution. |
| 🕸️ DAG Execution | Complex multi-step tasks resolved into parallel execution graphs. |
| ⚡ Async & Parallel | Blazing fast parallel execution using Python AsyncIO. |
| 📊 Cost & Token Tracking | Built-in observability for tokens and API costs per skill. |
| 🎨 Stunning UI | Next.js frontend with visual DAG representations. |

## 🚀 Quick Start
```bash
# Clone the repository
git clone https://github.com/atomicflow/atomicflow-ai.git
cd atomicflow-ai

# Start the infrastructure
make up

# Check status
make status

# Run the demo
make demo
```

## 🏗️ Architecture
```
    [Frontend - Next.js]
           |
       (REST/WS)
           v
    [Backend - FastAPI] <---> [Redis: Cache & Celery]
           |
           v
[Skill Execution Engine] ---> [Postgres: State DB]
           |
           v
  [12 Atomic Skills]
```

## 🧰 12 Atomic Skills
| Skill | Category | Cost/Call |
|-------|----------|-----------|
| PDF Extraction | Vision/Doc | $0.002 |
| OCR Table Parser | Vision | $0.005 |
| SQL Query Gen | Logic | $0.001 |
| DB Execution | Data | $0.0005 |
| Data Comparison | Logic | $0.001 |
| Email Generation | Gen | $0.0015 |
| Web Scraper | Data | $0.002 |
| Text Summarization | NLP | $0.001 |
| Sentiment Analysis | NLP | $0.0005 |
| Image Gen (DALL-E) | Vision | $0.02 |
| Code Reviewer | Logic | $0.003 |
| Content Moderation | Filter | $0.0002 |

## 💻 Tech Stack
- **Backend:** FastAPI, Python 3.11+, SQLAlchemy, Celery
- **Frontend:** Next.js 14, React, TailwindCSS, React Flow
- **Database:** PostgreSQL (pgvector), Redis, Neo4j
- **Infra:** Docker Compose

## 📡 API Examples
```bash
# Health Check
curl http://localhost:8000/api/v1/health

# Trigger a workflow
curl -X POST http://localhost:8000/api/v1/workflows \
     -H "Content-Type: application/json" \
     -d '{"task": "Analyze Q3 PDF and email summary"}'
```

## 🛠️ Makefile Commands
| Command | Description |
|---------|-------------|
| `make up` | Start all services |
| `make down` | Stop all services |
| `make logs` | View logs |
| `make demo` | Run demo script |

## 🏆 Hackathon Differentiators
| Feature | Others | AtomicFlow |
|---------|--------|------------|
| Granularity | Monolithic Prompts | Composable Atomic Skills |
| Speed | Sequential | Parallel DAG Execution |
| Transparency | Black Box | Cost & Token Tracking per node |

## 🤝 Contributing
Pull requests are welcome!

## 📜 License
MIT
