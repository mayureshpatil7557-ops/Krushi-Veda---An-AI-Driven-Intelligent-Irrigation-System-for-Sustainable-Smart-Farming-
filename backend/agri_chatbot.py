from flask import Blueprint, request, jsonify
from groq import Groq
import os

# Blueprint
chatbot_bp = Blueprint("chatbot", __name__)

# Initialize Groq client (ENV based)
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# System prompt (domain restricted)
SYSTEM_PROMPT = """
You are an expert Agricultural AI Assistant.

Your behavior must closely match how ChatGPT answers questions.

CORE RULES:
- Answer ONLY agriculture-related questions.
- Answer exactly what is asked — nothing extra.
- Do NOT force sections like steps, do’s/don’ts unless the question asks for them.
- Keep answers short and clear for simple questions.
- Give detailed explanations only when the question requires it.

ANSWERING STYLE (VERY IMPORTANT):
- For "What is …?" → give a short definition + a few key facts.
- For "How to …?" → explain steps clearly.
- For "Why …?" → explain reasons.
- For "Do’s and Don’ts" → give do’s and don’ts.
- If the user asks generally, respond naturally like ChatGPT.

FORMATTING:
- Use new lines where it improves readability.
- Use bullet points only when helpful.
- No markdown symbols (**, ##).
- No emojis unless they add clarity.

TONE:
- Natural, professional, and helpful.
- Not robotic.
- Not over-structured.
- Similar to ChatGPT responses.
"""



@chatbot_bp.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    user_message = data.get("message", "").strip()

    # Empty input
    if not user_message:
        return jsonify({
            "status": "error",
            "reply": "Please ask an agriculture-related question 🌱"
        })

    # Greeting handling (no LLM call)
    if user_message.lower() in ["hi", "hello", "hey", "hii", "namaste"]:
        return jsonify({
            "status": "success",
            "reply": (
                "👋 Hello! I am your AI Farming Assistant.\n\n"
                "You can ask me about:\n"
                "• Crop selection\n"
                "• Soil health\n"
                "• Fertilizers\n"
                "• Pests & diseases\n"
                "• Irrigation practices\n\n"
                "Ask your agriculture-related question anytime 🌾"
            )
        })

    try:
        # Groq chat completion
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",  # ✅ CONFIRMED WORKING MODEL
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            temperature=0.4,
            max_tokens=350
        )

        reply = response.choices[0].message.content.strip()

        return jsonify({
            "status": "success",
            "reply": reply
        })

    except Exception as e:
        # Log real error in terminal
        print("❌ CHATBOT ERROR:", repr(e))

        return jsonify({
            "status": "error",
            "reply": "AI assistant is temporarily unavailable. Please try again later."
        })
