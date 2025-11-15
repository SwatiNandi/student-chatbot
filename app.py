from flask import Flask, render_template, request
import os
import psycopg2
import requests

app = Flask(__name__)

# -------------------------
# DATABASE CONNECTION
# -------------------------
DATABASE_URL = os.environ.get("DATABASE_URL")

conn = psycopg2.connect(DATABASE_URL)
cur = conn.cursor()

# Create table if not exists
cur.execute("""
CREATE TABLE IF NOT EXISTS chat_logs (
    id SERIAL PRIMARY KEY,
    question TEXT,
    answer TEXT,
    timestamp TIMESTAMP DEFAULT NOW()
)
""")
conn.commit()

# -------------------------
# LLM API (OpenAI or Gemini)
# -------------------------

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

def ask_openai(message):
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": message}]
    }
    response = requests.post(url, json=data, headers=headers)
    return response.json()["choices"][0]["message"]["content"]


# -------------------------
# ROUTES
# -------------------------

@app.route("/", methods=["GET", "POST"])
def home():
    answer = ""
    if request.method == "POST":
        question = request.form["question"]

        # Ask the LLM
        answer = ask_openai(question)

        # Store in database
        cur.execute("INSERT INTO chat_logs (question, answer) VALUES (%s, %s)", (question, answer))
        conn.commit()

    return render_template("index.html", answer=answer)

# -------------------------

if __name__ == "__main__":
    app.run(debug=True)
