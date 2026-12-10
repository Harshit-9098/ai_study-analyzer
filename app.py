
import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai

load_dotenv()

app = Flask(__name__)

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

MODEL_NAME = "gemini-3.5-flash-lite"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/generate", methods=["POST"])
def generate_content():
    try:
        if client is None:
            return jsonify({
                "error": "Gemini API key missing. Check your .env file."
            }), 500

        data = request.get_json(silent=True) or {}

        topic = data.get("topic", "").strip()
        task = data.get("task", "explain")
        language = data.get("language", "English")
        difficulty = data.get("difficulty", "Beginner")
        number = data.get("number", 5)

        if not topic:
            return jsonify({"error": "Please enter a topic."}), 400

        if len(topic) > 2000:
            return jsonify({"error": "Topic is too long."}), 400

        if task not in ["explain", "notes", "mcq", "quiz", "summary"]:
            return jsonify({"error": "Invalid study task."}), 400

        try:
            number = int(number)
        except (TypeError, ValueError):
            number = 5

        number = max(1, min(number, 20))

        prompts = {
            "explain": "Explain the topic step by step with simple examples.",
            "notes": "Generate detailed, exam-oriented study notes.",
            "mcq": f"Generate {number} MCQs with four options, correct answers and explanations.",
            "quiz": f"Generate {number} quiz questions with four options and an answer key.",
            "summary": "Generate a short summary with important points."
        }

        prompt = f"""
You are SmartStudy AI, an educational assistant.

Topic: {topic}
Task: {prompts[task]}
Language: {language}
Difficulty: {difficulty}

Instructions:
- Use clear headings.
- Explain concepts accurately.
- Use bullet points.
- Include examples wherever useful.
- Highlight important exam points.
- Make the answer student-friendly.
"""

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        if not response.text:
            return jsonify({
                "error": "Gemini returned an empty response."
            }), 502

        return jsonify({"result": response.text}), 200

    except Exception as error:
        app.logger.exception("Gemini API request failed")
        return jsonify({
            "error": str(error)
        }), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "API route not found."}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Internal server error."}), 500


if __name__ == "__main__":
    app.run(debug=True)

