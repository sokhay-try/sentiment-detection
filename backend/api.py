from fastapi import FastAPI, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from sentiment import detect_sentiment

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/analyze")
async def analyze_csv(file: UploadFile):
    df = pd.read_csv(file.file)

    results = []
    for text in df["text"]:
        result = detect_sentiment(text)
        results.append({
            "text": text,
            "sentiment": result["Sentiment"],
            "scores": result["SentimentScore"]
        })

    return {"results": results}
