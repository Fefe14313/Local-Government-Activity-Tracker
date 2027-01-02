import json
import os
from datetime import datetime, timezone, timedelta

FILE_NAME = "data/government_documents.json"

# Load stored government documents
if not os.path.exists(FILE_NAME):
    print("Government document storage file not found.")
    exit()

with open(FILE_NAME, "r", encoding="utf-8") as file:
    documents = json.load(file)

print("======================================")
print("LOCAL GOVERNMENT ACTIVITY TRACKER")
print("======================================")
print("Loaded documents:", len(documents))

while True:
    print("\nSearch options:\n1. Search all updates\n2. Search updates from the last 24 hours\n3. Search updates from the last 7 days\n4. Exit")

    choice = input("\nChoose an option (1-4): ").strip()

    if choice == "4":
        print("Search program closed.")
        break

    if choice not in ["1", "2", "3"]:
        print("Invalid option. Please choose 1, 2, 3 or 4.")
        continue

    question = input("Enter a keyword: ").strip().lower()

    if not question:
        print("Please enter a keyword.")
        continue

    now = datetime.now(timezone.utc)

    if choice == "2":
        time_limit = now - timedelta(hours=24)
    elif choice == "3":
        time_limit = now - timedelta(days=7)
    else:
        time_limit = None

    results = []

    for document in documents:
        searchable_text = (
            document["source"] + " " + document["category"] + " " + document["text"]
        ).lower()

        if question not in searchable_text:
            continue

        timestamp = datetime.fromisoformat(document["timestamp"])
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)

        if time_limit is not None and timestamp < time_limit:
            continue

        results.append((document, timestamp))

    results.sort(key=lambda item: item[1], reverse=True)

    if results:
        print(len(results), "\nRelevant government updates:")

        for document, timestamp in results:
            age = now - timestamp
            print("|--------------------------------------")
            print("| Source:", document["source"])
            print("| Category:", document["category"])
            print("| Update:", document["text"])
            print("| Timestamp:", timestamp.isoformat())
            print("| Age:", age)
    else:
        print("\nNo matching government updates found.")