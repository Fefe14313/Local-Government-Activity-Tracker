
import json
import urllib.request

url = "http://localhost:11434/api/generate"

data = {
    "model": "qwen2.5:1.5b",
    "prompt": "Explain what a city council does in two simple sentences.",
    "stream": False
}

request = urllib.request.Request(
    url,
    data=json.dumps(data).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

try:
    response = urllib.request.urlopen(request)

    result = json.loads(response.read().decode("utf-8"))

    print("\nAnswer from local AI:")
    print(result["response"])

except Exception as error:
    print("Error connecting to Ollama:", error)
