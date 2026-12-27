
from kafka import KafkaConsumer
import json

consumer = KafkaConsumer(
    "government_updates",
    bootstrap_servers="localhost:9092",
    group_id="government_structured_reader",
    auto_offset_reset="latest",
    value_deserializer=lambda value: json.loads(value.decode("utf-8"))
)

print("Listening for structured government updates...")
print("Press CTRL+C to stop.\n")

try:
    for message in consumer:

        update = message.value

        print("| --------------------------------")
        print("| Government Update")
        print("| ID:", update["id"])
        print("| Source:", update["source"])
        print("| Category:", update["category"])
        print("| Text:", update["text"])
        print("| Timestamp:", update["timestamp"])
except KeyboardInterrupt:
    print("\nConsumer stopped.")

finally:
    consumer.close()
