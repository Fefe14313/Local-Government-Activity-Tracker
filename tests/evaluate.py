import json
import sys
import time
from datetime import datetime, timezone

from kafka import KafkaConsumer, KafkaProducer

sys.path.append("app")

import vector_store
from government_rag import load_documents, retrieve_documents, build_context, generate_answer

documents=load_documents()#read the documents and create a new topic for the test
topic="test_" + str(int(time.time()))
producer=KafkaProducer(bootstrap_servers="localhost:9092")

def create_consumer():#make a reader for the test topic
    return KafkaConsumer(topic, bootstrap_servers="localhost:9092", group_id=topic, auto_offset_reset="earliest", consumer_timeout_ms=20000)

vector_store.COLLECTION="test"
producer.send(topic, b"first message")
producer.flush()
consumer=create_consumer()
next(consumer)
start=time.time()

for document in documents[-20:]:#send 20 documents one by one and save them
    producer.send(topic, json.dumps(document).encode("utf-8"))
    producer.flush()
    message=next(consumer)
    vector_store.index_document(json.loads(message.value))

total_time=time.time()-start
print("Documents per second:",round(20/total_time,2))
print("Seconds from event to index:",round(total_time/20,2))
consumer.commit()
consumer.close()
for number in range(5):
    producer.send(topic, b"sent while the consumer is stopped")
producer.flush()
consumer=create_consumer()
recovered=0
for message in consumer:
    recovered=recovered+1
consumer.close()
producer.close()

print("Messages recovered after restart:",recovered,"/5")
vector_store.client.delete_collection("test")#delete the test table and go back to the real one
vector_store.COLLECTION="government_documents"
vector_store.sync_documents(documents)
dates=[]

for document in documents:
    dates.append(datetime.fromisoformat(document["timestamp"]))

age=datetime.now(timezone.utc) - max(dates)
print("Hours since the newest document:", round(age.total_seconds()/3600,1))

questions=["When and where is the Landmarks Preservation Commission public hearing?",
    "What are the Dining Out NYC public hearings?",
    "Who won the football world cup?"]#the last question is a trap

for question in questions:
    start=time.time()
    results=retrieve_documents(question,documents)
    answer="No relevant information was found."
    if results:answer=generate_answer(question, build_context(results))
    print("\nQuestion:",question)
    print("Answer:",answer)
    print("Seconds to answer:", round(time.time()-start,2))
