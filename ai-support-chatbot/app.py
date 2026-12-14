import json
import math
import random
import re
import sqlite3
from collections import Counter
from datetime import datetime
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
DB_NAME = "chat_logs.db"

STOP_WORDS = {"is", "the", "a", "an", "in", "on", "at", "to", "for", "of", "and", "or", "i", "my", "you", "do"}

def tokenize(text):
    words = re.findall(r"\b[a-z0-9]+\b", text.lower())
    return [w for w in words if w not in STOP_WORDS]

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interaction_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT NOT NULL,
            bot_response TEXT NOT NULL,
            matched_intent TEXT,
            confidence REAL,
            timestamp TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def log_interaction(user_msg, bot_resp, intent, confidence):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO interaction_logs (user_message, bot_response, matched_intent, confidence, timestamp) VALUES (?, ?, ?, ?, ?)",
        (user_msg, bot_resp, intent, round(float(confidence), 3), datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()

with open("intents.json", "r", encoding="utf-8") as file:
    data = json.load(file)

patterns_tokens = []
tags = []
responses_map = {}

for intent in data["intents"]:
    responses_map[intent["tag"]] = intent["responses"]
    for pattern in intent["patterns"]:
        patterns_tokens.append(tokenize(pattern))
        tags.append(intent["tag"])

# Compute IDF across all patterns
num_docs = len(patterns_tokens)
doc_freq = Counter(word for tokens in patterns_tokens for word in set(tokens))
idf = {word: math.log((num_docs + 1) / (df + 1)) + 1 for word, df in doc_freq.items()}

def tfidf_vector(tokens):
    tf = Counter(tokens)
    total = len(tokens) or 1
    return {w: (count / total) * idf.get(w, 1.0) for w, count in tf.items()}

pattern_vectors = [tfidf_vector(tokens) for tokens in patterns_tokens]

def cosine_sim(v1, v2):
    common = set(v1.keys()) & set(v2.keys())
    dot = sum(v1[w] * v2[w] for w in common)
    mag1 = math.sqrt(sum(val * val for val in v1.values()))
    mag2 = math.sqrt(sum(val * val for val in v2.values()))
    return dot / (mag1 * mag2) if mag1 and mag2 else 0.0

def get_bot_response(user_input):
    user_vec = tfidf_vector(tokenize(user_input))
    similarities = [cosine_sim(user_vec, p_vec) for p_vec in pattern_vectors]
    best_idx = max(range(len(similarities)), key=lambda i: similarities[i])
    best_score = similarities[best_idx]

    if best_score < 0.25:
        return "I'm sorry, I didn't quite understand that. Could you rephrase or contact support@example.com?", "fallback", best_score

    matched_tag = tags[best_idx]
    response = random.choice(responses_map[matched_tag])
    return response, matched_tag, best_score

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "").strip()
    if not user_message:
        return jsonify({"response": "Please enter a message."})

    bot_response, intent, confidence = get_bot_response(user_message)
    log_interaction(user_message, bot_response, intent, confidence)
    return jsonify({"response": bot_response, "intent": intent})

@app.route("/logs", methods=["GET"])
def view_logs():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, user_message, bot_response, matched_intent, confidence, timestamp FROM interaction_logs ORDER BY id DESC LIMIT 20")
    rows = cursor.fetchall()
    conn.close()
    return jsonify(rows)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)