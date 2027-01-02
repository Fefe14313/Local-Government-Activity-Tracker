from kafka import KafkaProducer
import json
import time
import urllib.request
from datetime import datetime, timezone

API_URL = "https://api.openpublica.com/v1/meetings?limit=20"
WAIT_SECONDS = 300

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda value: json.dumps(value).encode("utf-8")
)


def fetch_meetings():
    Request = urllib.request.Request(
        API_URL,
        headers={"User-Agent": "local-government-tracker"}
    )

    with urllib.request.urlopen(Request, timeout=30) as Response:
        return json.loads(Response.read().decode("utf-8"))["data"]


def to_update(Meeting):
    Title = Meeting.get("title", "Council meeting")
    Source = str(Meeting.get("government_id", "Local government")).replace("_", " ").replace("-", ", ").title()
    Summary = " ".join(str(Meeting.get("summary", "")).replace("#", " ").replace("*", " ").split())[:1500]
    Date = datetime.fromtimestamp(Meeting["epoch_timestamp"], timezone.utc)

    return {
        "id": "op-" + str(Meeting["meeting_id"]),
        "title": Title,
        "source": Source,
        "category": "Council Meetings",
        "location": Source,
        "text": Title + ". " + Summary,
        "timestamp": Date.isoformat()
    }


SentIDs = set()

print("OpenPublica producer started. Press CTRL+C to stop.\n")

try:
    while True:
        try:
            for Meeting in fetch_meetings():
                update = to_update(Meeting)

                if update["id"] not in SentIDs:
                    producer.send("government_updates", update)
                    SentIDs.add(update["id"])
                    print("Sent:", update["id"], update["title"])

            producer.flush()

        except Exception as Error:
            print("Could not fetch OpenPublica meetings:", Error)

        time.sleep(WAIT_SECONDS)

except KeyboardInterrupt:
    print("\nOpenPublica producer stopped.")

finally:
    producer.close()
