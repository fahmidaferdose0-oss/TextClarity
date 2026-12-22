from flask import Flask, render_template, request, jsonify
from text_engine import analyze_text, improve_clarity

app = Flask(__name__)

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/api/analyze")
def analyze():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Please enter some text first."}), 400
    return jsonify(analyze_text(text))

@app.post("/api/improve")
def improve():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Please enter some text first."}), 400
    return jsonify(improve_clarity(text))

if __name__ == "__main__":
    app.run(debug=True)
