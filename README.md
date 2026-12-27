git add .
git commit -m "Describe what changed"
git push

# Local Government Activity Tracker

## Mid-Project README and Restart Guide

**Project:** Real-Time RAG on Streaming Data with Kafka\
**Theme:** Local Government Activity Tracker\
**Programme:** M2 Data Science, IP Paris, 2026--2027\
**Status:** Mid-project checkpoint\
**Last documented checkpoint:** 27 December 2026\
**Working directory:** `C:\Users\zheboss`

------------------------------------------------------------------------

## 1. Project objective

Build a system that receives local-government updates through Apache
Kafka, stores them as timestamped documents, retrieves relevant recent
information, and uses a locally running pretrained language model to
generate answers to questions.

Example question:

> What happened with the public transport proposal?

The current prototype can retrieve a matching government update and ask
a local LLM to produce a short answer grounded in the retrieved context.

### Important scope note

The assignment brief explicitly mentions chunking, embeddings and a
vector store. The implementation so far uses simple keyword-based
retrieval over JSON documents. It is **not** embedding-based semantic
retrieval and does **not** use a vector database.

This difference must be discussed with the instructor. Do not describe
the current keyword search as vector search or claim that the full
vector-store requirement has been implemented.

The implementation has intentionally avoided adding technologies that
were not covered in the lectures, except for the agreed local LLM
runtime and Streamlit (planned).

------------------------------------------------------------------------

## 2. Current architecture

``` text
Government updates (currently sample data)
                 |
                 v
        Python Kafka producer
                 |
                 v
       Kafka topic: government_updates
                 |
                 v
       Python storage consumer
                 |
                 v
       government_documents.json
                 |
                 v
       Python keyword retrieval
       - question keywords
       - last 24 hours
       - newest first
                 |
                 v
       Context construction
                 |
                 v
       Local Qwen LLM through Ollama
                 |
                 v
       Natural-language answer
```

**Current limitation:** `government_rag.py` loads the JSON file once at
startup. It does not yet receive new updates while it is running. The
next development task is to make the application reflect newly arriving
Kafka messages.

------------------------------------------------------------------------

## 3. Technologies and tools

  -----------------------------------------------------------------------
  Technology              Purpose                 Status
  ----------------------- ----------------------- -----------------------
  Apache Kafka 4.3.1      Message broker and      Installed and tested
  (KRaft)                 topic                   

  Python 3.12             Application code        Installed

  `kafka-python` 3.0.13   Kafka producer and      Installed
                          consumer                

  JSON                    Structured event and    Used
                          document format         

  Python standard library JSON, timestamps,       Used
                          files, HTTP requests    

  Ollama                  Runs the LLM locally    Installed and tested

  Qwen 2.5 1.5B           Pretrained local        Downloaded and tested
                          language model          

  Streamlit               Planned user interface  Not started

  Embeddings / vector     Mentioned in project    Not implemented
  database                brief                   
  -----------------------------------------------------------------------

### Local LLM connection

-   Runtime: Ollama
-   Model: `qwen2.5:1.5b`
-   Local API: `http://localhost:11434/api/generate`
-   Python connection: built-in `urllib.request`
-   No separate Python AI framework was installed for this connection.

The model is downloaded locally. Ollama must be running when the
application sends it a request.

------------------------------------------------------------------------

## 4. Windows environment and installation details

### Computer

-   Operating system: Windows 11 Home
-   RAM: approximately 8 GB
-   Graphics: Intel Iris Xe integrated graphics
-   Java: Java 22
-   Python: Python 3.12

The small Qwen 1.5B model was selected as a practical starting point for
this computer.

### Kafka installation

Kafka archive downloaded:

`kafka_2.13-4.3.1.tgz`

Extracted directory:

`C:\kafka\kafka_2.13-4.3.1`

Kafka is configured in KRaft mode. The Kafka storage was formatted once.
**Do not format it again** as part of normal startup.

Previously observed cluster ID:

`ARwVu2CaSnSesOICG46nlA`

Kafka log directory in the configuration:

`/tmp/kraft-combined-logs`

On this Windows setup it resolved to:

`C:\tmp\kraft-combined-logs`

### Python package

Installed package:

``` cmd
python -m pip install kafka-python
```

The package version observed was `3.0.13`.

### Ollama model

Installed model:

``` text
qwen2.5:1.5b
```

Verified with:

``` cmd
ollama list
```

------------------------------------------------------------------------

## 5. Project files created so far

All current files are in:

`C:\Users\zheboss`

  -----------------------------------------------------------------------------
  File                          Purpose                 Status
  ----------------------------- ----------------------- -----------------------
  `producer_test.py`            Original simple text    Created
                                producer test           

  `consumer_test.py`            Original simple         Created
                                consumer test           

  `producer_structured.py`      Sends structured        Working
                                government updates to   
                                Kafka                   

  `consumer_structured.py`      Reads and displays      Working
                                structured Kafka        
                                updates                 

  `government_storage.py`       Consumes Kafka messages Working
                                and saves JSON          
                                documents               

  `government_documents.json`   Persistent collection   Contains 5 sample
                                of government updates   records

  `government_search.py`        Menu-based keyword      Tested
                                search with time        
                                filters                 

  `government_rag.py`           Retrieval, context      Working
                                construction and local  
                                LLM answer generation   

  `test_llm.py`                 Independent test of     Working
                                Python-to-Ollama        
                                connection              
  -----------------------------------------------------------------------------

Keep these files in the same working directory unless the code paths are
updated.

------------------------------------------------------------------------

## 6. Data schemas

### 6.1 Government update event

The producer sends JSON messages to the Kafka topic
`government_updates`.

Current event structure:

``` json
{
  "id": 1,
  "source": "City Council",
  "category": "Transport",
  "text": "New public transport proposal for Metro 18 announced.",
  "timestamp": "2026-12-26T13:38:02.842635+00:00"
}
```

  Field         Type              Meaning
  ------------- ----------------- --------------------------------------------------
  `id`          Integer           Identifier used by the current storage script
  `source`      String            Department or organization publishing the update
  `category`    String            Topic category
  `text`        String            Government update content
  `timestamp`   ISO 8601 string   Time the producer created the event

The timestamp is generated in UTC using:

``` python
datetime.now(timezone.utc).isoformat()
```

### 6.2 Current sample records

The five sample updates previously sent include:

  ------------------------------------------------------------------------
                     ID Source           Category         Text
  --------------------- ---------------- ---------------- ----------------
                      1 City Council     Transport        New public
                                                          transport
                                                          proposal for
                                                          Metro 18
                                                          announced.

                      2 Planning         Planning         Residential
                        Department                        building
                                                          renovation
                                                          proposed near
                                                          Polytechnique.

                      3 City Council     Environment      New policy to
                                                          reduce CO2
                                                          emissions
                                                          discussed.

                      4 Planning         Planning         Planning
                        Department                        application
                                                          decision
                                                          postponed until
                                                          next meeting.

                      5 City Council     Public Services  New shipment of
                                                          computers
                                                          expected next
                                                          semester.
  ------------------------------------------------------------------------

The JSON file also contains the timestamps generated when the events
were sent. The table above summarizes the content; it does not replace
the actual timestamps in the file.

### 6.3 Stored document schema

`government_documents.json` is a JSON array containing government update
objects with the same fields as the Kafka event.

``` json
[
  {
    "id": 1,
    "source": "City Council",
    "category": "Transport",
    "text": "New public transport proposal for Metro 18 announced.",
    "timestamp": "2026-12-26T13:38:02.842635+00:00"
  }
]
```

The example shows one array element for readability; the actual file
currently contains five records.

### 6.4 Retrieval result structure

The retrieval function returns a Python list of tuples:

``` python
[
    (document, timestamp),
    (document, timestamp)
]
```

Each tuple contains: - the original document dictionary; - the parsed
timestamp as a Python `datetime` object.

The current retrieval process: 1. Reads the user's question. 2. Extracts
words from the question. 3. Removes common stop words. 4. Checks for
matching words in each document's source, category and text. 5. Keeps
documents within the last 24 hours by default. 6. Sorts matches from
newest to oldest.

For questions with more than one remaining keyword, the current code
requires at least two matching words. For a one-keyword question, it
requires one match.

This is simple keyword retrieval, not semantic search.

### 6.5 LLM request schema

Python sends a JSON request to Ollama:

``` json
{
  "model": "qwen2.5:1.5b",
  "prompt": "Instructions, retrieved context and user question",
  "stream": false
}
```

The code reads the generated answer from the `response` field in
Ollama's JSON response.

The prompt tells the model to: - use only the provided government
context; - answer directly when the context contains the answer; - avoid
inventing facts; - say when the context does not contain the answer; -
keep the answer concise.

------------------------------------------------------------------------

## 7. Existing code behavior

### 7.1 `producer_structured.py`

-   Creates a `KafkaProducer`.
-   Uses `localhost:9092`.
-   Serializes Python dictionaries as JSON.
-   Sends five sample updates to `government_updates`.
-   Adds a UTC timestamp to each update.
-   Waits two seconds between updates.
-   Flushes after sending each update.

### 7.2 `consumer_structured.py`

-   Subscribes to `government_updates`.
-   Uses the consumer group `government_structured_reader`.
-   Deserializes JSON messages.
-   Prints the event ID, source, category, text and timestamp.
-   Runs until interrupted with `CTRL+C`.

### 7.3 `government_storage.py`

-   Reads messages from Kafka.
-   Skips older plain-text test messages that are not valid JSON.
-   Saves valid government update records to
    `government_documents.json`.
-   Uses an ID check to avoid storing an ID already present in the
    in-memory document list.
-   Writes the updated JSON list to disk.

**Known limitation:** IDs are currently checked only for duplicates
against the loaded file. If the producer is run again with the same five
IDs, those new records will not be added by this storage script. A
future version should use a more reliable event identifier or a
deliberate test-data reset procedure.

### 7.4 `government_search.py`

Provides a command-line menu: 1. Search all updates. 2. Search updates
from the last 24 hours. 3. Search updates from the last 7 days. 4. Exit.

It uses keyword matching and timestamp filtering.

### 7.5 `government_rag.py`

Current behavior: 1. Loads `government_documents.json` once at program
startup. 2. Accepts a question from the user. 3. Retrieves matching
documents from the last 24 hours. 4. Sorts results by timestamp, newest
first. 5. Displays the retrieved updates. 6. Builds a context string
containing source, category, text and date. 7. Sends the context and
question to Qwen through Ollama. 8. Displays the generated answer.

The retrieval function was improved to tokenize the question and
document text and remove common stop words. The LLM prompt was also
improved to encourage answers grounded in the context.

### 7.6 `test_llm.py`

A separate connection test using Python's built-in `urllib.request`.

It sends a simple prompt to Ollama and prints the generated text. This
test succeeded.

------------------------------------------------------------------------

## 8. Tests already performed

### Kafka tests

-   Kafka broker started successfully.
-   Topic `government_updates` created and described.
-   Topic has one partition and replication factor one.
-   Structured producer successfully sent five JSON events.
-   Structured consumer successfully displayed messages.
-   Storage consumer successfully wrote five records to
    `government_documents.json`.
-   Old plain-text test messages were skipped by the storage consumer.

### Search tests

The menu-based search was tested with: - valid and invalid menu
options; - keyword `postponed`; - keyword `environment`; - keyword
`planning` with a 24-hour filter; - a keyword with no matching results.

### Local LLM test

`test_llm.py` successfully generated an answer using the local Qwen
model.

### End-to-end RAG tests

The following tests were run successfully:

  -----------------------------------------------------------------------
  User question           Retrieved result        Generated answer
  ----------------------- ----------------------- -----------------------
  What happened with the  Metro 18 announcement   A new public transport
  public transport                                proposal for Metro 18
  proposal?                                       has been announced by
                                                  the City Council.

  What planning           Planning application    The planning
  application decision    decision postponed      application decision
  was postponed?                                  was postponed until the
                                                  next meeting.

  What changes were made  No relevant recent      No relevant recent
  to the downtown         information             information found.
  development project?                            
  -----------------------------------------------------------------------

The third test is important: the program did not invent a downtown
development update that was absent from the sample documents.

### Console interruption

A `KeyboardInterrupt` occurred when `CTRL+C` was pressed while the
program was waiting for another question. This was a manual
interruption, not a failure of retrieval or LLM generation.

------------------------------------------------------------------------

## 9. How to restart the project after a break

The following instructions assume the files remain in `C:\Users\zheboss`
and Kafka's data directory has not been deleted.

### Terminal 1 --- Start Kafka

Open a new **Command Prompt (CMD)** window.

Run:

``` cmd
set KAFKA=C:\kafka\kafka_2.13-4.3.1
set KAFKA_HEAP_OPTS=-Xmx1G -Xms1G
call "%KAFKA%\bin\windows\kafka-server-start.bat" "%KAFKA%\config\server.properties"
```

Leave this window open. It is the Kafka broker window.

Do not run Kafka storage formatting commands during normal startup.

### Terminal 2 --- Check the Kafka topic

Open a second CMD window:

``` cmd
set KAFKA=C:\kafka\kafka_2.13-4.3.1
call "%KAFKA%\bin\windows\kafka-topics.bat" --describe --topic government_updates --bootstrap-server localhost:9092
```

The topic should already exist. If it does, do not create it again.

If the topic genuinely does not exist, create it with:

``` cmd
call "%KAFKA%\bin\windows\kafka-topics.bat" --create --topic government_updates --bootstrap-server localhost:9092
```

### Terminal 3 --- Check Ollama and the model

Open a third CMD window:

``` cmd
ollama list
```

Confirm that `qwen2.5:1.5b` appears.

If Ollama is not already running, start the Ollama application from the
Windows Start menu. Then test the model:

``` cmd
ollama run qwen2.5:1.5b
```

Enter a short test prompt. Exit the interactive model with:

``` text
/bye
```

Keep Ollama running in the background while using the RAG application.

### Terminal 4 --- Run the RAG application

Open a fourth CMD window:

``` cmd
cd C:\Users\zheboss
python government_rag.py
```

Try:

``` text
What happened with the public transport proposal?
```

Then:

``` text
What planning application decision was postponed?
```

Exit cleanly by typing:

``` text
exit
```

### Optional --- Run the producer again

Only do this when deliberately generating new test events:

``` cmd
cd C:\Users\zheboss
python producer_structured.py
```

**Warning:** the current producer uses IDs 1--5, and the current storage
script skips IDs already present. Re-running it will therefore not
necessarily add new records to the existing JSON file.

### Optional --- Run the storage consumer

To receive Kafka messages and save them to the JSON file:

``` cmd
cd C:\Users\zheboss
python government_storage.py
```

Leave it running while new events are produced. Stop it with `CTRL+C`.

The storage consumer has its own consumer group and reads according to
its configured offset behavior. The exact messages it receives depend on
the group's committed offsets and the consumer configuration.

------------------------------------------------------------------------

## 10. Useful command reference

  -----------------------------------------------------------------------------------------------------------------------------------------------------------
  Purpose                             Command
  ----------------------------------- -----------------------------------------------------------------------------------------------------------------------
  Go to project folder                `cd C:\Users\zheboss`

  Check Python                        `python --version`

  Check installed Kafka Python        `python -m pip show kafka-python`
  package                             

  Check Ollama model                  `ollama list`

  Start Qwen interactively            `ollama run qwen2.5:1.5b`

  Test Python--Ollama connection      `python test_llm.py`

  Start RAG application               `python government_rag.py`

  Run structured producer             `python producer_structured.py`

  Run structured consumer             `python consumer_structured.py`

  Run storage consumer                `python government_storage.py`

  Run keyword search menu             `python government_search.py`

  Describe Kafka topic                `call "%KAFKA%\bin\windows\kafka-topics.bat" --describe --topic government_updates --bootstrap-server localhost:9092`
  -----------------------------------------------------------------------------------------------------------------------------------------------------------

For Kafka CLI commands, define the variable in each new CMD window
first:

``` cmd
set KAFKA=C:\kafka\kafka_2.13-4.3.1
```

------------------------------------------------------------------------

## 11. Known limitations and cautions

1.  **No vector database yet.** The current implementation stores JSON
    documents in a file and retrieves them by keywords.
2.  **No embeddings yet.** The current retrieval is not semantic
    embedding retrieval.
3.  **No chunking yet.** Each government update is currently treated as
    one document.
4.  **No live refresh in the RAG application.** The JSON file is loaded
    once at startup.
5.  **Sample data only.** The five current records are test data, not a
    live feed from an actual local-government portal.
6.  **Duplicate IDs.** The storage script skips records whose IDs
    already exist.
7.  **Small local model.** Qwen 1.5B can make mistakes. Answers must be
    checked against retrieved source documents.
8.  **Limited retrieval logic.** Keyword matching may miss relevant
    documents when the wording of a question differs from the wording in
    the update.
9.  **No formal performance evaluation yet.** Throughput, indexing
    delay, query latency, freshness and fault tolerance have not yet
    been measured.
10. **Single Kafka partition and replication factor one.** This is a
    local development setup, not a fault-tolerant production deployment.

------------------------------------------------------------------------

## 12. Next development tasks

Recommended order:

### Priority 1 --- Make updates visible while the application is running

-   Decide how the RAG application will receive newly stored documents.
-   Avoid relying on a JSON file loaded only once at startup.
-   Test a new Kafka event arriving while the application is active.

### Priority 2 --- Improve data handling

-   Make event identifiers unique.
-   Handle duplicate events deliberately.
-   Test restart and replay behavior.
-   Preserve timestamps and source information.

### Priority 3 --- Improve RAG answers

-   Keep the retrieved source information visible.
-   Make the model identify which update supports its answer.
-   Test questions with missing, ambiguous and conflicting information.
-   Check that the model does not invent details.

### Priority 4 --- Clarify the vector-store requirement

-   Ask the instructor whether a lecture-aligned document-store
    implementation is acceptable.
-   If embeddings and a vector database are mandatory, ask which
    implementation or course-approved method is expected before adding
    new technology.

### Priority 5 --- Build the Streamlit interface

-   Add a question input.
-   Display the answer.
-   Display retrieved government updates and their timestamps.
-   Show a clear message when no relevant recent update is found.

### Priority 6 --- Evaluate the system

Measure, where possible: - number of messages processed; - ingestion
throughput; - delay between event creation and availability for
retrieval; - question-to-answer latency; - answer freshness; - behavior
after a consumer or broker restart.

### Priority 7 --- Prepare deliverables

-   README and reproducible setup instructions;
-   source code;
-   dataset description and source links;
-   scientific report of at least five pages;
-   presentation slides;
-   ZIP archive and GitHub repository;
-   contribution record for each team member.

------------------------------------------------------------------------

## 13. Academic explanation of the current prototype

A concise and accurate description for the report or oral presentation:

> We implemented a streaming prototype using Apache Kafka and Python.
> Structured local-government updates are published to a Kafka topic and
> consumed by a Python storage process, which saves timestamped JSON
> documents. A retrieval component filters documents by recency and
> matches question keywords against the document content. The retrieved
> information is assembled into a context and sent to a locally running
> pretrained Qwen language model through Ollama. The model generates a
> natural-language answer using the supplied context. The current
> prototype demonstrates Kafka ingestion, timestamp-aware keyword
> retrieval and local LLM-based answer generation. Embedding-based
> retrieval, vector storage and live refresh of the query application
> remain outstanding tasks.

------------------------------------------------------------------------

## 14. Restart checklist

When returning to the project, follow this order:

-   [ ] Open Kafka broker window and start Kafka.
-   [ ] Check that `government_updates` exists.
-   [ ] Check that Ollama is running and `qwen2.5:1.5b` is installed.
-   [ ] Open the project folder in another terminal.
-   [ ] Run `python government_rag.py`.
-   [ ] Test the Metro 18 question.
-   [ ] Test the postponed planning application question.
-   [ ] Continue with the next development task: live updates.

**Important:** Do not reformat Kafka storage, delete the Kafka data
directory, or overwrite `government_documents.json` unless intentionally
resetting the project and its test data.
