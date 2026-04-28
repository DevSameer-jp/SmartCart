import requests, json

r = requests.post("http://localhost:8000/api/recommend", json={"query": "I want to buy groceries", "user_id": 1})
print("STATUS:", r.status_code)
data = r.json()
print("Results:", len(data))
for i, d in enumerate(data):
    print(f"  {i+1}. {d['store_name']} - {d['offer_type']} {d['offer_value']}% via {d['card_name']}")
if data and data[0].get("explanation"):
    print(f"\nAI Explanation: {data[0]['explanation']}")
