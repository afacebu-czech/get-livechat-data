import requests
import json
import time

# --- CONFIG ---
url = "https://api.livechatinc.com/v3.6/agent/action/list_archives"
auth = ("94b7a876-7d35-4643-a1dc-78044651d11c", "us-south1:zGz4-EO6-rxpOt-vyTOApsu2hnQ")  # replace with your credentials
headers = {"Content-Type": "application/json"}
limit = 100

# --- INITIAL PAYLOAD ---
body = {"limit": limit, "page_id": None}

count = 1  # batch counter

while True:
    print(f"Fetching batch {count}...")

    response = requests.post(url, headers=headers, json=body, auth=auth)

    # Check if request succeeded
    if response.status_code != 200:
        raise Exception(f"Request failed: {response.status_code} - {response.text}")

    data = response.json()

    # --- Save to JSON file ---
    filename = f"raw_data/transcript_batch_{count}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"✅ Saved {filename}")

    # --- Get next page ID ---
    next_page_id = data.get("next_page_id")

    if not next_page_id:
        print("🚀 No more pages left.")
        break

    # --- Prepare next request ---
    body = {"page_id": next_page_id}
    count += 1

    # Optional: pause between requests to avoid hitting rate limits
    time.sleep(1)
