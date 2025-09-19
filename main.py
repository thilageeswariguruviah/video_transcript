import os

from flask import Flask, request, jsonify, render_template
from chatbot import assistant

app = Flask(__name__)

@app.route("/")
def index():
  """Serve the chatbot UI."""
  return render_template("index.html")

@app.route("/transcript")
def get_transcript():
    """Serve the transcript file."""
    try:
        with open("transcript.txt", "r") as f:
            transcript = f.read()
        return jsonify({"transcript": transcript})
    except FileNotFoundError:
        return jsonify({"error": "Transcript file not found"}), 404

@app.route("/chatbot", methods=["POST"])
def chat():
    data = request.get_json()
    question = data.get("question")
    if not question:
        return jsonify({"error": "No question provided"}), 400

    response = assistant.handle_question(question)
    return jsonify({"response": response})

@app.route("/chatbot/mode", methods=["POST"])
def set_mode():
    data = request.get_json()
    mode = data.get("mode")
    if not mode:
        return jsonify({"error": "No mode provided"}), 400

    response = assistant.set_mode(mode)
    return jsonify({"response": response})

if __name__ == "__main__":
  port = int(os.environ.get("PORT", 8081))
  app.run(debug=True, host="0.0.0.0", port=port)
