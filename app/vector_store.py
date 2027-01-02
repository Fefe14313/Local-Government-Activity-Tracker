import json
import urllib.request
import uuid
from datetime import datetime, timezone

from qdrant_client import QdrantClient, models

COLLECTION="government_documents"
client=QdrantClient(url="http://localhost:6333")

def get_embedding(Text):#turn a text into numbers
    Data={"model":"nomic-embed-text","input":Text}
    Request=urllib.request.Request("http://localhost:11434/api/embed",data=json.dumps(Data).encode("utf-8"),headers={"Content-Type":"application/json"})
    Response=urllib.request.urlopen(Request,timeout=180)
    return json.loads(Response.read())["embeddings"][0] #give back the list of numbers

def get_full_text(Document): #put all the important information in one text
    Title=str(Document.get("title",""))
    Source=str(Document.get("source",""))
    Category=str(Document.get("category",""))
    Text=str(Document.get("text",""))
    return Title+" "+Source+" "+Category+" "+Text

def create_collection():
    if not client.collection_exists(COLLECTION):
        client.create_collection(COLLECTION,vectors_config=models.VectorParams(size=768,distance=models.Distance.COSINE))

def index_document(Document):
    create_collection()
    DocumentID=str(Document["id"])
    FullText=get_full_text(Document)
    SameDocument=models.Filter(must=[models.FieldCondition(key="document_id", match=models.MatchValue(value=DocumentID))])
    client.delete(COLLECTION,points_selector=SameDocument)

    for Start in range(0, len(FullText),500):#cut the text in small parts of 500 letters
        Chunk=FullText[Start:Start+500]
        Point=models.PointStruct(id=str(uuid.uuid4()),vector=get_embedding(Chunk),payload={"document_id":DocumentID,"full_text":FullText})
        client.upsert(COLLECTION, points=[Point])

def sync_documents(Documents):
    create_collection()
    Points=client.scroll(COLLECTION,limit=10000)[0]
    IndexedTexts={}
    for Point in Points:
        IndexedTexts[Point.payload["document_id"]]=Point.payload["full_text"]#save a document only if it is new or different
    for Document in Documents:
        if IndexedTexts.get(str(Document["id"])) != get_full_text(Document):
            index_document(Document)

def search_documents(Question,Documents,Hours=168):#find the best documents for a question
    sync_documents(Documents)
    QuestionVector=get_embedding(Question)
    Points=client.query_points(COLLECTION,query=QuestionVector,limit=50).points
    Results=[]
    AlreadyFound=[]
    for Point in Points:
        DocumentID=Point.payload["document_id"]
        if DocumentID in AlreadyFound or Point.score < 0.5:
            continue
        for Document in Documents:
            if str(Document["id"])!=DocumentID:
                continue
            DocumentDate=datetime.fromisoformat(Document["timestamp"])
            if DocumentDate.tzinfo is None:
                DocumentDate=DocumentDate.replace(tzinfo=timezone.utc)
            AgeHours=(datetime.now(timezone.utc)-DocumentDate).total_seconds()/3600
            IsUpdate=Document.get("record_type","government_update")=="government_update"
            if Hours is not None and IsUpdate and AgeHours > Hours:
                continue
            Recency=0.5**(max(AgeHours,0)/72)
            Score=0.7*Point.score+0.3*Recency#70% meaning and 30% date
            Results.append((Score,Document,DocumentDate))
            AlreadyFound.append(DocumentID)

    Results.sort(key=lambda Item:Item[0],reverse=True)
    return [(Document,DocumentDate) for Score,Document,DocumentDate in Results[:5]]