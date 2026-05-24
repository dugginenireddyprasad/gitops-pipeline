# app/main.py
from flask import Flask, jsonify
import os

app = Flask(__name__)

@app.route("/")
def index():
    return jsonify({
        "service": "gitops-pipeline-app",
        "version": os.getenv("APP_VERSION", "unknown"),
        "status": "running"
    })

@app.route("/healthz")
def health():
    return jsonify({"status": "healthy"}), 200

@app.route("/ready")
def ready():
    return jsonify({"status": "ready"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
