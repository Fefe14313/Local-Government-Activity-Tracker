from kafka import KafkaProducer
import time

producer = KafkaProducer(bootstrap_servers="localhost:9092",value_serializer=lambda value: value.encode("utf-8"))

government_updates = ["City council meeting: New public transport of Metro 18 proposal announced.",
"Planning application: Residential Polytechnique building Renovation proposed.",
"City council: New environmental no CO2 policy discussed.",
"Planning application: Decision postponed until next meeting.",
"City council: New shipment of computer to arrive next semester."
]

for update in government_updates:
    producer.send("government_updates", update)
    producer.flush()

    print("Sent:", update)

    time.sleep(2)

producer.close()

print("UPDATE [producer_test.py] All government updates sent!")
