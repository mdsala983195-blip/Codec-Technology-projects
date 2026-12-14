# AI-Powered Customer Support Chatbot

An NLP-based customer support chatbot built with Python, Flask, Scikit-Learn (TF-IDF + Cosine Similarity), and SQLite for logging user interactions.

## Features
- Intent classification using TF-IDF vectorization and cosine similarity.
- Contextual fallback responses for unrecognized queries.
- SQLite logging (`chat_logs.db`) recording user queries, matched intents, confidence scores, and timestamps.
- `/logs` endpoint to inspect recent interaction history.

## Setup & Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/<your-username>/ai-support-chatbot.git
   cd ai-support-chatbot
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Open `http://127.0.0.1:5000` in your browser.
