import pandas as pd
from sentiment import detect_sentiment

# Load CSV file
df = pd.read_csv("sentiment_texts.csv")

results = []

print("Processing...", len(df), "texts\n")

for text in df["text"]:
    result = detect_sentiment(text)
    results.append({
        "text": text,
        "sentiment": result["Sentiment"],
        "positive": result["SentimentScore"]["POSITIVE"],
        "negative": result["SentimentScore"]["NEGATIVE"],
        "neutral": result["SentimentScore"]["NEUTRAL"],
        "mixed": result["SentimentScore"]["MIXED"]
    })

# Convert results to DataFrame
out_df = pd.DataFrame(results)

# Save the detailed results
out_df.to_csv("sentiment_results.csv", index=False)

print("Saved detailed results to sentiment_results.csv\n")

# ---------- NEW PART: COUNT + PERCENTAGE ----------
counts = out_df["sentiment"].value_counts()
total = len(out_df)

print("=== Sentiment Distribution ===")
for sentiment in ["POSITIVE", "NEGATIVE", "NEUTRAL", "MIXED"]:
    count = counts.get(sentiment, 0)
    percentage = (count / total) * 100
    print(f"{sentiment}: {count} texts ({percentage:.2f}%)")

# Save summary to CSV
summary_df = pd.DataFrame({
    "sentiment": ["POSITIVE", "NEGATIVE", "NEUTRAL", "MIXED"],
    "count": [counts.get("POSITIVE", 0), counts.get("NEGATIVE", 0),
              counts.get("NEUTRAL", 0), counts.get("MIXED", 0)],
    "percentage": [
        (counts.get("POSITIVE", 0) / total) * 100,
        (counts.get("NEGATIVE", 0) / total) * 100,
        (counts.get("NEUTRAL", 0) / total) * 100,
        (counts.get("MIXED", 0) / total) * 100
    ]
})

summary_df.to_csv("sentiment_summary.csv", index=False)

print("\nSaved summary to sentiment_summary.csv")
