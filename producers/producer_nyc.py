from kafka import KafkaProducer
import json
import re
import html
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API_URL = "https://data.cityofnewyork.us/resource/dg92-zbpx.json"
WAIT_SECONDS = 300

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda value: json.dumps(value).encode("utf-8")
)


def clean_text(Text):
    Text = re.sub(r"<[^>]+>", " ", html.unescape(str(Text)))
    return " ".join(Text.split())


def fetch_notices():
    Today = datetime.now(timezone.utc).strftime("%Y-%m-%dT23:59:59")

    Parameters = urllib.parse.urlencode({
        "$limit": 30,
        "$order": "start_date DESC",
        "$where": f"section_name='Public Hearings and Meetings' AND start_date<='{Today}'"
    })

    Request = urllib.request.Request(
        API_URL + "?" + Parameters,
        headers={"User-Agent": "local-government-tracker"}
    )

    with urllib.request.urlopen(Request, timeout=30) as Response:
        return json.loads(Response.read().decode("utf-8"))


def to_update(Notice):
    Title = clean_text(Notice.get("short_title", "Public notice"))
    Agency = clean_text(Notice.get("agency_name", "New York City"))
    Description = clean_text(Notice.get("additional_description_1", ""))[:1500]
    NoticeType = clean_text(Notice.get("type_of_notice_description", ""))
    EventDate = Notice.get("event_date", "")[:16].replace("T", " at ")
    AddressFields = ["street_address_1", "street_address_2", "city", "state", "zip_code"]
    Address = ", ".join(clean_text(Notice[Field]) for Field in AddressFields if Notice.get(Field))

    Parts = [Title, NoticeType]

    if EventDate:
        Parts.append("Event date: " + EventDate)

    if Address:
        Parts.append("Address: " + Address)

    Parts.append(Description)

    return {
        "id": "nyc-" + Notice["request_id"],
        "title": Title,
        "source": Agency,
        "category": "Public Meetings",
        "location": Address or "New York City",
        "text": ". ".join(Part for Part in Parts if Part),
        "timestamp": Notice["start_date"][:19] + "+00:00"
    }


SentIDs = set()

print("NYC producer started. Press CTRL+C to stop.\n")

try:
    while True:
        try:
            for Notice in fetch_notices():
                update = to_update(Notice)

                if update["id"] not in SentIDs:
                    producer.send("government_updates", update)
                    SentIDs.add(update["id"])
                    print("Sent:", update["id"], update["title"])

            producer.flush()

        except Exception as Error:
            print("Could not fetch NYC notices:", Error)

        time.sleep(WAIT_SECONDS)

except KeyboardInterrupt:
    print("\nNYC producer stopped.")

finally:
    producer.close()
