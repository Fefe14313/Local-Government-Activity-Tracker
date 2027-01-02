
from kafka import KafkaConsumer

consumer = KafkaConsumer(
    "government_updates",
    bootstrap_servers="localhost:9092",
    group_id="government_tracker_live",
    auto_offset_reset="earliest",
    value_deserializer=lambda value: value.decode("utf-8")
)

print("Listening for government updates...")
print("Press CTRL+C to stop.\n")

try:
    for message in consumer:
        print("New government update:", message.value)

except KeyboardInterrupt:
    print("\nConsumer stopped.")

finally:
    consumer.close()
