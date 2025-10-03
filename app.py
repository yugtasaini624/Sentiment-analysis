from flask import Flask, render_template, request, jsonify
from transformers import pipeline

app = Flask(__name__)

try:
    nlp = pipeline(
        "text-classification",
        model="j-hartmann/emotion-english-distilroberta-base",  # emotion model
        return_all_scores=True 
    )
    MODEL_MODE = "emotion"
    print("Loaded emotion model.")
except Exception as e:
    print("Could not load emotion model, falling back to sentiment pipeline:", e)
    nlp = pipeline("sentiment-analysis")
    MODEL_MODE = "sentiment"

# Map emotion labels 
def map_emotion_to_custom(label: str, score: float, threshold=0.50):
    label = label.lower()
    if score < threshold:
        return "Neutral (low confidence) 😐"
    if label in ("joy", "happy", "happiness"):
        return "Happy 😄"
    if label in ("sadness", "sad"):
        return "Sad 😢"
    if label in ("anger", "angry"):
        return "Aggressive 😡"
    # everything else -> neutral
    return "Neutral 😐"

# Map POSITIVE/NEGATIVE (fallback) 
def map_sentiment_to_custom(label: str, score: float, threshold=0.85):
    if label.upper() == "POSITIVE":
        return "Happy 😄" if score >= threshold else "Neutral 😐"
    elif label.upper() == "NEGATIVE":
        return "Aggressive 😡" if score >= threshold else "Sad 😢"
    else:
        return "Neutral 😐"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    sentence = (data.get("sentence") or "").strip()

    if not sentence:
        return jsonify({"error": "Please enter a sentence."})
    try:
        if MODEL_MODE == "emotion":
            all_scores = nlp(sentence)[0] 
            best = max(all_scores, key=lambda x: x["score"])
            raw_label = best["label"]
            score = float(best["score"])
            custom_label = map_emotion_to_custom(raw_label, score, threshold=0.50)
 
            topk = sorted(all_scores, key=lambda x: x["score"], reverse=True)[:3]
            detail = [{"label": x["label"], "score": round(x["score"], 4)} for x in topk]
        else: 
            res = nlp(sentence)[0]
            raw_label = res["label"]
            score = float(res["score"])
            custom_label = map_sentiment_to_custom(raw_label, score, threshold=0.85)
            detail = [{"label": raw_label, "score": round(score, 4)}]

        return jsonify({
            "sentiment": custom_label,
            "score": round(score, 4),
            "detail": detail
        })

    except Exception as e:
        print("Error during analysis:", e)
        return jsonify({"error": "Analysis failed. Try again."}), 500

if __name__ == "__main__":
    app.run(debug=True)