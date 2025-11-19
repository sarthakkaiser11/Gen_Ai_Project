# test.py
import requests

def test_api():
    # Note: Using "query" instead of "question" to match your API
    response = requests.post(
        "http://localhost:8000/ask",
        json={"query": "Tell me about Tax regulations in india"}
    )
    print("Status Code:", response.status_code)
    print("Response Body:", response.json())

if __name__ == "__main__":
    test_api()