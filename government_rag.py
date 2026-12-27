
import json
import os
import urllib.request
from datetime import datetime, timezone, timedelta

FILE_NAME = "government_documents.json"

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:1.5b"


def load_documents():

    if not os.path.exists(FILE_NAME):
        print("Document file not found.")
        return []

    with open(FILE_NAME, "r", encoding="utf-8") as file:
        return json.load(file)



import re

def retrieve_documents(question, documents, hours=24):

    now = datetime.now(timezone.utc)
    time_limit = now - timedelta(hours=hours)

    # Remove common words that do not help identify the topic
    stop_words = {
        "what", "when", "where", "who", "why", "how",
        "the", "and", "with", "for", "was", "were",
        "is", "are", "did", "does", "do", "about",
        "happened", "to", "of", "in", "on", "a", "an"
    }

    keywords = re.findall(r"\b[a-zA-Z0-9]+\b", question.lower())
    keywords = [word for word in keywords if word not in stop_words]

    results = []

    for document in documents:

        text = (
            document["source"] + " " +
            document["category"] + " " +
            document["text"]
        ).lower()

        timestamp = datetime.fromisoformat(
            document["timestamp"]
        )

        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)

        if timestamp < time_limit:
            continue

        document_words = set(
            re.findall(r"\b[a-zA-Z0-9]+\b", text)
        )

        matching_words = [
            word for word in keywords
            if word in document_words
        ]

        # Require at least two matching words for longer questions
        if len(keywords) <= 1:
            minimum_matches = 1
        else:
            minimum_matches = 2

        if len(matching_words) >= minimum_matches:
            results.append((document, timestamp))

    results.sort(key=lambda item: item[1], reverse=True)

    return results


def build_context(results):

    if not results:
        return ""

    context = ""

    for document, timestamp in results:

        context += (
            f"Source: {document['source']}\n"
            f"Category: {document['category']}\n"
            f"Information: {document['text']}\n"
            f"Date: {timestamp.isoformat()}\n\n"
        )

    return context


def generate_answer(question, context):

    prompt = f"""
You are a local government information assistant.

Answer the question using the government updates in the context.

Important rules:
- Read all the provided updates carefully.
- Answer directly when the information is available.
- Do not say information is missing if the context contains the answer.
- Do not invent dates, decisions or details.
- If the context does not answer the question, say so.
- Keep the answer clear and concise.

Government updates:
{context}

Question:
{question}

Answer:
"""

    data = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    try:
        response = urllib.request.urlopen(request, timeout=180)

        result = json.loads(
            response.read().decode("utf-8")
        )

        return result["response"]

    except Exception as error:
        return "Error generating answer: " + str(error)


# Main program

documents = load_documents()

print("\nLOCAL GOVERNMENT ACTIVITY TRACKER")
print("Documents loaded:", len(documents))
print("AI model:", MODEL_NAME)
print("Using government updates from the last 24 hours.")
print("Type 'exit' to quit.")

while True:

    question = input("\nYour question: ").strip()

    if question.lower() == "exit":
        print("Program closed.")
        break

    if not question:
        continue

    results = retrieve_documents(question, documents)

    context = build_context(results)

    if not results:
        print("\nNo relevant recent information found.")
        continue

    print("\nRelevant government updates:")

    for document, timestamp in results:
        print("--------------------------------")
        print("Source:", document["source"])
        print("Information:", document["text"])
        print("Date:", timestamp.isoformat())

    print("\nGenerating answer with local AI...")

    answer = generate_answer(question, context)

    print("\nAI ANSWER:")
    print(answer)
