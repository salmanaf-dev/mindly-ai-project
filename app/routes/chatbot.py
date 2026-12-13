from flask import Blueprint, jsonify, render_template, request

from app.services.chatbot import answer as get_chatbot_answer

bp = Blueprint("chatbot", __name__)


@bp.get("/chatbot")
def page():
    # Informational page; live chat runs via /api/chatbot with human-approved RAG + guardrails.
    return render_template("chatbot.html")


@bp.post("/api/chatbot")
def api_chat():
    payload = request.get_json(silent=True) or {}
    question = str(payload.get("question", "")).strip()
    if not question:
        return jsonify({"error": "Pertanyaan tidak boleh kosong."}), 400
    if len(question) > 500:
        return jsonify({"error": "Pertanyaan maksimal 500 karakter."}), 400

    result = get_chatbot_answer(question)
    return jsonify(
        {
            "answer": result.get("answer", ""),
            "sources": result.get("sources", []),
        }
    )