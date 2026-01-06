from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import numpy as np

MODEL = "SamLowe/roberta-base-go_emotions"

tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForSequenceClassification.from_pretrained(MODEL)

id2label = model.config.id2label

positive_set = {
    "joy", "love", "gratitude", "approval", "pride", "excitement", "optimism"
}

negative_set = {
    "anger", "annoyance", "disapproval", "disgust", "fear", "nervousness",
    "remorse", "sadness", "disappointment", "embarrassment"
}

neutral_set = {"neutral"}

mixed_set = {
    "surprise", "confusion", "realization", "caring", "curiosity", "amusement"
}


def is_mixed(text, pos, neg):
    """
    Relaxed MIXED detection logic.
    If the sentence contains contrast words (but/however/although)
    AND at least some positive AND strong negative exists,
    we classify it as MIXED.
    """
    text_lower = text.lower()
    has_contrast = any(c in text_lower for c in ["but", "however", "although", "though"])

    # NEW relaxed rules (Option A)
    # Rule 1: text contains contrast + some positive + strong negative
    if has_contrast and pos > 0.01 and neg > 0.20:
        return True

    return False


def map_to_four_classes(text, emotion_scores):
    pos = sum(emotion_scores.get(e, 0) for e in positive_set)
    neg = sum(emotion_scores.get(e, 0) for e in negative_set)
    neu = sum(emotion_scores.get(e, 0) for e in neutral_set)
    mix = sum(emotion_scores.get(e, 0) for e in mixed_set)

    total = pos + neg + neu + mix
    if total == 0:
        total = 1

    scores = {
        "POSITIVE": pos / total,
        "NEGATIVE": neg / total,
        "NEUTRAL": neu / total,
        "MIXED": mix / total
    }

    # Use relaxed MIXED logic
    if is_mixed(text, scores["POSITIVE"], scores["NEGATIVE"]):
        return "MIXED", scores

    # Pick overall winner
    sentiment = max(scores, key=scores.get)
    return sentiment, scores


def detect_sentiment(text):
    inputs = tokenizer(text, return_tensors="pt", truncation=True)
    logits = model(**inputs).logits
    probs = torch.softmax(logits, dim=1)[0].detach().numpy()

    emotion_scores = {
        id2label[i]: float(probs[i])
        for i in range(len(probs))
    }

    sentiment, sentiment_scores = map_to_four_classes(text, emotion_scores)

    return {
        "Sentiment": sentiment,
        "SentimentScore": {k: round(v, 4) for k, v in sentiment_scores.items()}
    }
