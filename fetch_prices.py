from datetime import datetime, timezone
import requests

API_URL = "https://www.cheapshark.com/api/1.0/deals"

def fetch_deals(store_id=1, page_size=60):
    params = {
        "storeID": store_id,
        "pageSize": page_size
    }
    headers = {
        "User-Agent": "price-history-detector/1.0"
    }

    response = requests.get(API_URL, params=params, headers=headers, timeout=15)
    response.raise_for_status()
    raw_deals = response.json()

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    cleaned_deals = []

    for item in raw_deals:
        cleaned_deals.append({
            "game_id": item["gameID"],
            "title": item["title"],
            "store_id": item["storeID"],
            "normal_price": float(item["normalPrice"]),
            "sale_price": float(item["salePrice"]),
            "claimed_discount_pct": round(float(item["savings"]), 2),
            "timestamp": timestamp
        })

    return cleaned_deals

if __name__ == "__main__":
    deals = fetch_deals()
    print(f"Fetched {len(deals)} deals.\n")
    for deal in deals[:5]:
        print(
            f"{deal['title']} | Normal: ${deal['normal_price']:.2f} | "
            f"Sale: ${deal['sale_price']:.2f} | Claimed: {deal['claimed_discount_pct']}%"
        )