# AI-Powered Customer Support Chatbot

An NLP-based customer support chatbot built with Python, Flask, and SQLite for intent matching and logging user interactions.

## Features
- Intent classification using TF-IDF vectorization and cosine similarity.
- Contextual fallback responses for unrecognized queries.
- SQLite logging (`chat_logs.db`) recording user queries, matched intents, confidence scores, and timestamps.
- `/logs` endpoint to inspect recent interaction history.

## Setup & Installation

1. Clone the repository and open the project folder:

    git clone [https://github.com/mdsala983195-blip/Codec-Technology-projects.git](https://github.com/mdsala983195-blip/Codec-Technology-projects.git)
    cd Codec-Technology-projects/ai-support-chatbot

2. Install dependencies:

    pip install -r requirements.txt

3. Run the application:

    python app.py

4. Open `[http://127.0.0.1:5000](http://127.0.0.1:5000)` in your browser.
