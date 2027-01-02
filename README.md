# Local Government Activity Tracker

Real-time RAG on streaming government data with Kafka.

M2 Data Science project, IP Paris 2026-2027, by Shaili Tuil and Felix Cadene.

## Goal

Ask questions about recent local government activity and get an answer generated from the latest collected information.

## Pipeline

```text
NYC City Record API      OpenPublica API
        |                       |
        +-----> Kafka topic <---+
              government_updates
                      |
              storage consumer
                |            |
          JSON file      chunks + embeddings
                             |
                          Qdrant
                             |
             retrieval (similarity + recency)
                             |
                    Qwen 2.5 1.5B (Ollama)
                             |
                     Streamlit interface
```

- The producers query the APIs every 5 minutes.
- Documents are cut into chunks of 500 characters and embedded with nomic-embed-text.
- Final score = 0.7 x cosine similarity + 0.3 x recency (half-life 72 hours).
- Results below a similarity of 0.5 are removed and the 5 best documents are kept.
- Government updates older than the selected time window are excluded.

## Data sources

| Source | Content | Link |
|---|---|---|
| NYC City Record | Public hearings and meetings of New York City | https://data.cityofnewyork.us/resource/dg92-zbpx.json |
| OpenPublica | AI-generated summaries of local council meetings, which may contain errors | https://api.openpublica.com/v1/meetings?limit=20 |

No API key is needed. The data file also contains a few fictional sample documents used for the first tests.

## Project structure

| Path | Content |
|---|---|
| `app/streamlit_app.py` | Web interface and admin page |
| `app/government_rag.py` | Retrieval, context and answer generation |
| `app/vector_store.py` | Chunking, embeddings, Qdrant search |
| `app/government_search.py` | Simple keyword search in the terminal |
| `producers/` | NYC, OpenPublica and sample data producers |
| `consumers/` | Storage and indexing consumer |
| `tests/` | Connection tests and evaluation script |
| `data/government_documents.json` | Collected documents |
| `docker-compose.yml` | Kafka and Qdrant |
| `results.txt` | Evaluation results |

## Installation

Requirements: Docker Desktop, Ollama, conda.

```bash
git clone https://github.com/Fefe14313/Local-Government-Activity-Tracker.git
cd Local-Government-Activity-Tracker
conda create -n rag python=3.12
conda activate rag
pip install -r requirements.txt
ollama pull qwen2.5:1.5b
ollama pull nomic-embed-text
```

## Run

Open Docker Desktop and Ollama, then from the project root (macOS or Linux):

```bash
conda activate rag
bash start.sh
```

The interface opens at http://localhost:8501. The demonstration admin password is `1234`.

Press Ctrl+C to stop, then `docker compose down` to stop Kafka and Qdrant.

Optional: `python producers/producer_structured.py` sends the fictional sample updates.

## Evaluation

```bash
docker compose up -d
python tests/evaluate.py
```

It measures ingestion throughput, the delay between an event and its indexing, message recovery after a consumer restart, data freshness and answer latency.

To compare keyword search and embedding search on 10 questions:

```bash
docker compose up -d
python tests/questions.py
```

The results of our run are in `results_questions.txt`.
