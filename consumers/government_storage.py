from kafka import KafkaConsumer
import json
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "app"))

from vector_store import index_document, sync_documents

FILE_NAME = "data/government_documents.json"

documents = []

if os.path.exists(FILE_NAME):
    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            documents = json.load(file)

        if not isinstance(documents, list):
            documents = []

    except (json.JSONDecodeError, ValueError):
        print("Existing file is empty or invalid. Starting with an empty list.")

try:
    sync_documents(documents)
    print("Vector store ready.")
except Exception as Error:
    print("Could not index the documents:", Error)

consumer = KafkaConsumer(
    "government_updates",
    bootstrap_servers="localhost:9092",
    group_id="government_storage_group_v2",
    auto_offset_reset="earliest",
    value_deserializer=lambda value: value.decode("utf-8")
)

print("Government document storage started.")
print("Press CTRL+C to stop.\n")

try:
    for message in consumer:
        raw_message = message.value

        try:
            update = json.loads(raw_message)
        except json.JSONDecodeError:
            print("Skipped old plain-text message:", raw_message)
            continue

        if os.path.exists(FILE_NAME):
            with open(FILE_NAME, "r", encoding="utf-8") as file:
                documents = json.load(file)

        documents = [doc for doc in documents if doc["id"] != update["id"]]
        documents.append(update)

        with open(FILE_NAME, "w", encoding="utf-8") as file:
            json.dump(documents, file, indent=4, ensure_ascii=False)

        print("Stored government update:", update["id"])

        try:
            index_document(update)
        except Exception as Error:
            print("Could not index the update:", Error)

except KeyboardInterrupt:
    print("\nStorage process stopped.")

finally:
    consumer.close()