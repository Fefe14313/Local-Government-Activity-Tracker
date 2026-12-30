
import json
import os
import re
import urllib.request

from datetime import datetime, timezone, timedelta


FILE_NAME = "data/government_documents.json"

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:1.5b"


def load_documents():
    if not os.path.exists(FILE_NAME):
        print("Document file not found.")
        return []

    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            Documents = json.load(file)

        if isinstance(Documents, list):
            return Documents

        return []

    except (json.JSONDecodeError, OSError):
        print("Could not read the document file.")
        return []


def save_documents(Documents):
    try:
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            json.dump(
                Documents,
                file,
                indent=4,
                ensure_ascii=False
            )

        return True

    except OSError as Error:
        print("Could not save the documents:", Error)
        return False


def add_document(
    Title,
    Source,
    Category,
    Text,
    RecordType="government_update",
    Project="",
    Status="",
    Location=""
):
    Documents = load_documents()

    ExistingIDs = []

    for Document in Documents:
        try:
            ExistingIDs.append(int(Document.get("id", 0)))
        except (ValueError, TypeError):
            continue

    if ExistingIDs:
        NewID = max(ExistingIDs) + 1
    else:
        NewID = 1

    NewDocument = {
        "id": NewID,
        "record_type": RecordType,
        "title": Title,
        "source": Source,
        "category": Category,
        "project": Project,
        "status": Status,
        "location": Location,
        "text": Text,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    Documents.append(NewDocument)

    if save_documents(Documents):
        return True

    return False



def update_document(
    DocumentID,
    Title,
    Source,
    Category,
    Text,
    RecordType="government_update",
    Project="",
    Status="",
    Location=""
):
    Documents = load_documents()

    for Document in Documents:

        if str(Document.get("id")) == str(DocumentID):

            # Update the existing information
            Document["title"] = Title
            Document["source"] = Source
            Document["category"] = Category
            Document["text"] = Text
            Document["record_type"] = RecordType
            Document["project"] = Project
            Document["status"] = Status
            Document["location"] = Location

            # Keep the original timestamp.
            # Record when the information was edited.
            Document["updated_at"] = datetime.now(
                timezone.utc
            ).isoformat()

            return save_documents(Documents)

    print("Document not found:", DocumentID)
    return False

def delete_document(DocumentID):

    Documents = load_documents()

    UpdatedDocuments = [
        Document for Document in Documents
        if str(Document.get("id")) != str(DocumentID)
    ]

    if len(UpdatedDocuments) == len(Documents):
        print("Document not found:", DocumentID)
        return False

    return save_documents(UpdatedDocuments)

def normalize(Word):
    if len(Word) > 3 and Word.endswith("s"):
        return Word[:-1]
    return Word

def retrieve_documents(Question, Documents, Hours=168):
    CurrentTime = datetime.now(timezone.utc)

    if Hours is not None:
        TimeLimit = CurrentTime - timedelta(hours=Hours)
    else:
        TimeLimit = None

    StopWords = {
        "what", "when", "where", "who", "why", "how",
        "the", "and", "with", "for", "was", "were",
        "is", "are", "did", "does", "do", "about",
        "happened", "to", "of", "in", "on", "a", "an",
        "which", "has", "have", "had", "it", "this",
        "that", "me", "tell", "show", "give",
        "can", "could", "would", "should", "please",
        "there", "their", "they", "them", "its"
    }

    Keywords = re.findall(r"\b[a-zA-Z0-9]+\b", Question.lower())
    Keywords = [normalize(Word) for Word in Keywords if Word not in StopWords]

    if not Keywords:
        return []

    Results = []

    for Document in Documents:

        DocumentText = (
            str(Document.get("title", "")) + " " +
            str(Document.get("source", "")) + " " +
            str(Document.get("category", "")) + " " +
            str(Document.get("project", "")) + " " +
            str(Document.get("status", "")) + " " +
            str(Document.get("location", "")) + " " +
            str(Document.get("text", ""))
        ).lower()

        try:
            DocumentDate = datetime.fromisoformat(Document["timestamp"])

            if DocumentDate.tzinfo is None:
                DocumentDate = DocumentDate.replace(tzinfo=timezone.utc)

        except (KeyError, ValueError, TypeError):
            continue

        RecordType = Document.get(
            "record_type",
            "government_update"
        )

        if TimeLimit is not None:
            if RecordType == "government_update":
                if DocumentDate < TimeLimit:
                    continue

        DocumentWords = {normalize(Word)
            for Word in re.findall(r"\b[a-zA-Z0-9]+\b", DocumentText)
        }

        MatchingWords = [
            Word for Word in Keywords
            if Word in DocumentWords
        ]


        # Additional related words for government updates
        RelatedWords = {
            "cinema": ["movie", "movies", "film", "films"],
            "movie": ["cinema", "film"],
            "update": ["announcement", "announced", "information"],
            "planning": ["application", "building"],
        }

        for Word in Keywords:
            if Word in RelatedWords:
                for RelatedWord in RelatedWords[Word]:
                    if RelatedWord in DocumentWords:
                        MatchingWords.append(RelatedWord)

        if len(Keywords) == 1:
            MinimumMatches = 1
        else:
            MinimumMatches = 2

        if len(MatchingWords) >= MinimumMatches:
            Results.append((Document, DocumentDate))

    Results.sort(
        key=lambda Item: Item[1],
        reverse=True
    )

    return Results[:5]


def build_context(Results):
    if not Results:
        return ""

    Context = ""

    for Document, DocumentDate in Results:

        RecordType = Document.get(
            "record_type",
            "government_update"
        )

        if RecordType == "background_context":
            InformationType = "ADMIN BACKGROUND CONTEXT"

        elif RecordType == "project_information":
            InformationType = "PROJECT INFORMATION"

        elif RecordType == "frequently_asked_question":
            InformationType = "FREQUENTLY ASKED QUESTION"

        else:
            InformationType = "GOVERNMENT UPDATE"

        Context += (
            f"Information type: {InformationType}\n"
            f"Title: {Document.get('title', 'Not provided')}\n"
            f"Source: {Document.get('source', 'Unknown')}\n"
            f"Category: {Document.get('category', 'Unknown')}\n"
            f"Project: {Document.get('project', 'Not specified')}\n"
            f"Status: {Document.get('status', 'Not specified')}\n"
            f"Location: {Document.get('location', 'Not specified')}\n"
            f"Information: {Document.get('text', '')}\n"
            f"Date added: {DocumentDate.isoformat()}\n\n"
        )

    return Context


def generate_answer(Question, Context):
    Prompt = f"""
You are a local government information assistant.

Answer the user's question using ONLY the information
provided in the context below.

Do not use your general knowledge.
Do not invent information.
Do not assume that an event happened if it is not mentioned.

If the context does not contain enough information
to answer the question, say:
"No relevant information was found in the retrieved documents."

Important rules:
- Do not invent facts, dates, decisions or project details.
- Clearly distinguish official government updates from admin background context.
- Background context is additional information. It does not automatically mean that a decision has been approved.
- If a project is marked as pending, do not describe it as approved.
- If the information is not available, say that you do not have enough information.
- Give a clear and simple answer.
- Mention the source or project when it is useful.

Government information:

{Context}

User question:

{Question}

Answer:
"""

    Data = {
        "model": MODEL_NAME,
        "prompt": Prompt,
        "stream": False
    }

    Request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(Data).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    try:
        Response = urllib.request.urlopen(
            Request,
            timeout=180
        )

        Result = json.loads(
            Response.read().decode("utf-8")
        )

        return Result["response"]

    except Exception as Error:
        return "Error generating answer: " + str(Error)


def main():
    Documents = load_documents()

    print("\nLOCAL GOVERNMENT ACTIVITY TRACKER")
    print("Documents loaded:", len(Documents))
    print("AI model:", MODEL_NAME)
    print("Using government information from the last 7 days.")
    print("Type 'exit' to quit.")

    while True:
        Question = input("\nYour question: ").strip()

        if Question.lower() == "exit":
            print("Program closed.")
            break

        if not Question:
            continue

        Documents = load_documents()

        Results = retrieve_documents(
            Question,
            Documents,
            Hours=168
        )

        if not Results:
            print("\nNo relevant recent information found.")
            continue

        Context = build_context(Results)

        print("\nRelevant government information:")

        for Document, DocumentDate in Results:
            print("--------------------------------")
            print("Title:", Document.get("title", "Not provided"))
            print("Category:", Document.get("category", "Unknown"))
            print("Information:", Document.get("text", ""))
            print("Date:", DocumentDate.isoformat())

        print("\nGenerating answer with local AI...")

        Answer = generate_answer(
            Question,
            Context
        )

        print("\nAI ANSWER:")
        print(Answer)


if __name__ == "__main__":
    main()
