import google.generativeai as genai
from app.config import Config


# -------------------------------
# Prompt Builder
# -------------------------------
def build_gemini_prompt(user_text, context, agent_type):
    base_rules = """
You are a medical support AI assistant.
You are NOT a doctor.

Strict rules:
- Do NOT diagnose diseases
- Do NOT prescribe medicines
- Do NOT give dosage instructions
- Provide only general health guidance
- Always include a medical disclaimer
"""

    if agent_type == "medical_ai":
        role_prompt = """
Task:
Analyze symptoms and give general medical guidance.

Format:
1. Brief understanding
2. General care approach
3. Safety advice
4. When to see a doctor
"""

    elif agent_type == "home_remedy_ai":
        role_prompt = """
Task:
Provide general home care suggestions.

Format:
1. Self-care tips
2. Lifestyle advice
3. Safety disclaimer
"""

    else:
        role_prompt = "Provide general health guidance."

    return f"""
{base_rules}

Conversation context:
{context}

User message:
{user_text}

{role_prompt}
"""


# -------------------------------
# Confidence Score
# -------------------------------
def calculate_confidence(text):
    keywords = [
        "pain", "fever", "cough", "headache",
        "tired", "fatigue", "nausea", "stress"
    ]

    text = text.lower()
    hits = sum(1 for k in keywords if k in text)

    score = 0.3
    if len(text.split()) > 5:
        score += 0.2
    if hits >= 1:
        score += 0.2
    if hits >= 3:
        score += 0.1

    return min(round(score, 2), 1.0)


# -------------------------------
# Fallback
# -------------------------------
def fallback_response(agent_type):
    if agent_type == "medical_ai":
        return {
            "reply": (
                "I can provide general health guidance.\n\n"
                "Doctors usually focus on:\n"
                "- Managing discomfort\n"
                "- Rest and hydration\n\n"
                "⚠️ Please consult a certified doctor."
            ),
            "confidence_score": 0.4
        }

    if agent_type == "home_remedy_ai":
        return {
            "reply": (
                "🏡 General home care tips:\n"
                "- Stay hydrated\n"
                "- Rest well\n"
                "- Eat nutritious food\n\n"
                "🌿 These are not medical treatments."
            ),
            "confidence_score": 0.4
        }

    return {"reply": "Please describe your symptoms.", "confidence_score": 0.3}


# -------------------------------
# MAIN AI FUNCTION (FIXED)
# -------------------------------
def analyze_symptoms(text, context, agent_type):
    api_key = Config.GEMINI_API_KEY

    if not api_key:
        return fallback_response(agent_type)

    try:
        genai.configure(api_key=api_key)

        model = genai.GenerativeModel("models/gemini-pro-latest")


        prompt = build_gemini_prompt(text, context, agent_type)

        response = model.generate_content(prompt)

        ai_text = response.text.strip()
        confidence = calculate_confidence(text)

        return {
            "reply": ai_text,
            "confidence_score": confidence
        }

    except Exception as e:
        print("🔥 GEMINI ERROR:", repr(e))
        raise e

