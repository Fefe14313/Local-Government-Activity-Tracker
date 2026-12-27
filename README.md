# 🏛️ Local Government Activity Tracker

### Real-Time RAG on Streaming Data with Kafka

\<p align="center">   \<img src="[https://img.shields.io/badge/Project-M2%20Data%20Science-blue?style=for-the-badge](https://img.shields.io/badge/Project-M2%20Data%20Science-blue?style=for-the-badge)" />   \<img src="[https://img.shields.io/badge/Kafka-Streaming-black?style=for-the-badge&logo=apachekafka](https://img.shields.io/badge/Kafka-Streaming-black?style=for-the-badge\&logo=apachekafka)" />   \<img src="[https://img.shields.io/badge/Python-3.12-yellow?style=for-the-badge&logo=python](https://img.shields.io/badge/Python-3.12-yellow?style=for-the-badge\&logo=python)" />   \<img src="[https://img.shields.io/badge/AI-Local%20LLM-green?style=for-the-badge](https://img.shields.io/badge/AI-Local%20LLM-green?style=for-the-badge)" /> \</p>

---

## 🌍 What is this project about?

The idea of this project is pretty simple: **what if we could ask questions about recent local government decisions and get answers directly from the latest available information?**

For example:

- What happened with the public transport proposal?
- Which planning application was postponed?
- What new environmental policies were discussed?

We are building a small application that collects government updates, processes them in real time using Kafka, stores the information and uses a local AI model to answer questions.

The project is part of our M2 Data Science programme at IP Paris (2026–2027).

---

## ⚙️ How does it work?

Here is the pipeline we are currently working on:

```text
     GOVERNMENT UPDATES
              |
              v
       KAFKA PRODUCER
              |
              v
      KAFKA TOPIC
   government_updates
              |
              v
       KAFKA CONSUMER
              |
              v
     PYTHON DOCUMENT STORAGE
    government_documents.json
              |
              v
       KEYWORD RETRIEVAL
       + TIME FILTERING
              |
              v
       CONTEXT PREPARATION
              |
              v
       LOCAL AI MODEL
       Qwen 2.5 1.5B
              |
              v
        GENERATED ANSWER
```

The goal is to make the system work with continuously arriving information, so that answers can reflect recent government updates.

---

## 🛠️ Technologies used

| Technology    | What we use it for                        |
| ------------- | ----------------------------------------- |
| 🐍 Python     | Main programming language                 |
| Apache Kafka  | Streaming government updates              |
| kafka-python  | Connecting Python to Kafka                |
| JSON          | Storing structured government information |
| Ollama        | Running an AI model locally               |
| Qwen 2.5 1.5B | Generating answers                        |
| Streamlit     | Planned interface                         |

We also use Python's built-in libraries for timestamps, JSON handling, file management and HTTP requests.

We chose a small local model because our development computer has 8 GB of RAM.

---

## 📁 Project structure

```text
Local-Government-Activity-Tracker/
│
├── producer_test.py
├── consumer_test.py
│
├── producer_structured.py
├── consumer_structured.py
│
├── government_storage.py
├── government_documents.json
├── government_search.py
├── government_rag.py
│
├── test_llm.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

A quick explanation of the main files:

| File                        | Description                                    |
| --------------------------- | ---------------------------------------------- |
| `producer_structured.py`    | Sends government updates to Kafka              |
| `consumer_structured.py`    | Reads updates from Kafka                       |
| `government_storage.py`     | Saves updates in a JSON file                   |
| `government_documents.json` | Stores the collected documents                 |
| `government_search.py`      | Searches updates using keywords                |
| `government_rag.py`         | Retrieves information and generates AI answers |
| `test_llm.py`               | Tests the connection to Ollama                 |

---

## 📦 Data format

Each government update is stored as a JSON object.

Example:

```json
{
    "id": 1,
    "source": "City Council",
    "category": "Transport",
    "text": "New public transport proposal for Metro 18 announced.",
    "timestamp": "2026-12-26T13:38:02.842635+00:00"
}
```

The fields are:

- `id`: identifier of the update
- `source`: organisation publishing the information
- `category`: type of government activity
- `text`: actual information
- `timestamp`: date and time of the update (UTC)

---

## 🤖 The AI part

For the language model, we decided to use **Qwen 2.5 1.5B**, running locally through Ollama.

We are not training a language model from scratch. Instead, we use an existing pretrained model and provide it with the information retrieved by our Python program.

The process is:

1. The user asks a question.
2. Python searches for relevant recent updates.
3. The retrieved documents are added to a context.
4. The context and question are sent to Qwen.
5. Qwen generates an answer using the supplied information.

We also instruct the model not to invent information when the context does not contain an answer.

---

## 🧪 Current tests

We have tested the first version with five sample government updates.

| Question                                                    | Result                          |
| ----------------------------------------------------------- | ------------------------------- |
| What happened with the public transport proposal?           | ✅ Correct answer about Metro 18 |
| What planning application decision was postponed?           | ✅ Correct answer                |
| What changes were made to the downtown development project? | ✅ No information invented       |

The local LLM connection and the basic Kafka pipeline have both been tested successfully.

---

## 🚧 What still needs to be done?

This is a work in progress! We have a working first prototype, but there is still quite a bit to improve.

- [x] Install and configure Kafka
- [x] Create a Kafka producer
- [x] Create a Kafka consumer
- [x] Store government updates in JSON
- [x] Implement basic keyword retrieval
- [x] Install and test a local pretrained LLM
- [x] Connect Python to Ollama
- [x] Generate answers using retrieved context
- [ ] Make new Kafka updates available while the application is running
- [ ] Improve document management and retrieval
- [ ] Implement or clarify the embedding and vector-store requirement
- [ ] Build the Streamlit interface
- [ ] Evaluate ingestion speed and answer latency
- [ ] Prepare the final report and presentation

---

## ⚠️ A note about the current version

The current retrieval method is based on keyword matching and timestamps.

Although we already have a working basic RAG pipeline, **we have not yet implemented embeddings or a vector database**. These are mentioned in the project assignment and remain an important point to address.

The current data is also sample data rather than a live connection to a local government portal.

---

## 💻 Running the project locally

### 1. Requirements

- Windows 11
- Python 3.12
- Apache Kafka 4.3.1
- Java 22
- Ollama
- Qwen 2.5 1.5B

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Start Kafka

Open a terminal and run:

```cmd
set KAFKA=C:\kafka\kafka_2.13-4.3.1
set KAFKA_HEAP_OPTS=-Xmx1G -Xms1G
call "%KAFKA%\bin\windows\kafka-server-start.bat" "%KAFKA%\config\server.properties"
```

Keep this terminal open.

### 4. Check the Ollama model

```bash
ollama list
```

If needed:

```bash
ollama run qwen2.5:1.5b
```

### 5. Start the RAG application

In another terminal:

```bash
cd C:\Users\zheboss\Local-Government-Activity-Tracker
python government_rag.py
```

You can now ask questions about the stored government updates.

Type `exit` to close the application.

---

## 🎯 Final goal

By the end of the project, we want to have a system that can receive new government updates, process them continuously, retrieve relevant information based on a user's question and generate clear answers using a local language model.

The idea is to make local government activity easier to follow without having to read through lots of separate documents and announcements.

---

\<p align="center">
&#x20; \<b>Made as part of the M2 Data Science project — IP Paris 2026–2027\</b>
&#x20; \<br>
&#x20; \<i>Still building, testing and improving! 🚀\</i>
\</p>
