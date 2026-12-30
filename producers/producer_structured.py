
from kafka import KafkaProducer
import json
import time
from datetime import datetime, timezone

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda value: json.dumps(value).encode("utf-8")
)

government_updates = [
    {"id": 1,"source": "City Council","category": "Transport","text": "New public transport proposal for Metro 18 announced."
    },
    {"id": 2,"source": "Planning Department","category": "Planning","text": "Residential building renovation proposed near Polytechnique."
    },
    {"id": 3,"source": "City Council","category": "Environment","text": "New policy to reduce CO2 emissions discussed."
    },
    {"id": 4,"source": "Planning Department","category": "Planning","text": "Planning application decision postponed until next meeting."
    },
    {"id": 5,"source": "City Council","category": "Public Services","text": "New shipment of computers expected next semester."
    }
]

for update in government_updates:

    update["timestamp"] = datetime.now(timezone.utc).isoformat()

    producer.send("government_updates", update)
    producer.flush()

    print("Sent:", update)

    time.sleep(2)

producer.close()

print("All structured updates sent!")