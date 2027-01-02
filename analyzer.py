import sqlite3
import pandas as pd

DB_NAME = "prices.db"

def load_data():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM price_history", conn)
    conn.close()
    return df

def analyze_deals():
    df = load_data()
    if df.empty:
        return pd.DataFrame()

    df["timestamp"] = pd.to_datetime(df["timestamp"])

    stats = df.groupby("game_id").agg(
        avg_price=("sale_price", "mean"),
        min_price=("sale_price", "min"),
        max_price=("sale_price", "max"),
        std_price=("sale_price", "std"),
        snapshots=("sale_price", "count")
    ).reset_index()

    latest = df.sort_values("timestamp").groupby("game_id").tail(1)
    merged = pd.merge(latest, stats, on="game_id")

    merged["std_price"] = merged["std_price"].fillna(0.0)

    def calc_z_score(row):
        if row["std_price"] == 0:
            return 0.0
        return round((row["sale_price"] - row["avg_price"]) / row["std_price"], 2)

    def calc_real_discount(row):
        if row["avg_price"] == 0:
            return 0.0
        return round(((row["avg_price"] - row["sale_price"]) / row["avg_price"]) * 100, 2)

    def classify_deal(row):
        if row["snapshots"] < 2:
            return "Needs More History"
        if row["z_score"] <= -1.0 or row["real_discount_pct"] >= 10.0:
            return "Genuine Deal"
        if row["claimed_discount_pct"] >= 20.0 and row["sale_price"] >= row["avg_price"] * 0.98:
            return "Suspicious / Flat"
        return "Normal Price"

    merged["z_score"] = merged.apply(calc_z_score, axis=1)
    merged["real_discount_pct"] = merged.apply(calc_real_discount, axis=1)
    merged["verdict"] = merged.apply(classify_deal, axis=1)

    merged["avg_price"] = merged["avg_price"].round(2)
    return merged.sort_values(by=["z_score", "claimed_discount_pct"], ascending=[True, False])

if __name__ == "__main__":
    results = analyze_deals()
    print(f"Analyzed {len(results)} unique games.\n")
    cols = ["title", "sale_price", "avg_price", "claimed_discount_pct", "z_score", "verdict"]
    print(results[cols].head(10).to_string(index=False))