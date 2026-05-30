import os
import json
from google import genai
from google.genai import errors

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

BOLLARD_STATE = {
    "status": "closed",
    "last_activity": "No activity yet",
    "emergency": False,
}


def local_bollard_intent(user_message):
    text = user_message.lower()

    if "open" in text or "raise" in text or "తెరువు" in text:
        return "OPEN_BOLLARD"

    if "close" in text or "మూసివేయి" in text or "క్లోజ్" in text:
        return "CLOSE_BOLLARD"

    if "status" in text or "స్థితి" in text:
        return "STATUS_CHECK"

    if "last" in text or "activity" in text or "చివరి" in text:
        return "LAST_ACTIVITY"

    if "emergency on" in text or "ఎమర్జెన్సీ ఆన్" in text:
        return "EMERGENCY_ON"

    if "emergency off" in text or "ఎమర్జెన్సీ ఆఫ్" in text:
        return "EMERGENCY_OFF"

    return None


def ask_gemini(user_message):
    prompt = f"""
You are a helpful AI assistant inside a Smart AI Bollard dashboard.

You can answer ANY question like a normal AI assistant.
You can answer in English or Telugu based on the user's language.

If the user asks a bollard control command, return that intent.
If the user asks any general question, answer normally.

Return ONLY valid JSON. No markdown.

Available intents:
OPEN_BOLLARD
CLOSE_BOLLARD
STATUS_CHECK
LAST_ACTIVITY
EMERGENCY_ON
EMERGENCY_OFF
GENERAL_QUESTION
UNKNOWN

Current bollard state:
{BOLLARD_STATE}

User message:
{user_message}

Return JSON format:
{{
  "intent": "INTENT_NAME",
  "reply": "your helpful answer in the same language as user"
}}
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )

        text = response.text.strip()
        text = text.replace("```json", "").replace("```", "").strip()

        return json.loads(text)

    except errors.ClientError as e:
        print("Gemini API error:", e)

        intent = local_bollard_intent(user_message)

        if intent:
            return {
                "intent": intent,
                "reply": "Command received."
            }

        return {
            "intent": "GENERAL_QUESTION",
            "reply": "Gemini API quota is over. Please try again later or enable billing."
        }

    except Exception as e:
        print("AI error:", e)

        intent = local_bollard_intent(user_message)

        if intent:
            return {
                "intent": intent,
                "reply": "Command received."
            }

        return {
            "intent": "UNKNOWN",
            "reply": "Sorry, I could not understand that."
        }


def process_ai_command(user_message):
    ai = ask_gemini(user_message)

    intent = ai.get("intent", "GENERAL_QUESTION")
    reply = ai.get("reply", "")

    if intent == "OPEN_BOLLARD":
        BOLLARD_STATE["status"] = "open"
        BOLLARD_STATE["last_activity"] = "OPEN_BOLLARD"
        reply = "Bollard opened successfully."

    elif intent == "CLOSE_BOLLARD":
        BOLLARD_STATE["status"] = "closed"
        BOLLARD_STATE["last_activity"] = "CLOSE_BOLLARD"
        reply = "Bollard closed successfully."

    elif intent == "STATUS_CHECK":
        reply = f"The bollard is currently {BOLLARD_STATE['status']}."

    elif intent == "LAST_ACTIVITY":
        reply = f"Last activity was {BOLLARD_STATE['last_activity']}."

    elif intent == "EMERGENCY_ON":
        BOLLARD_STATE["emergency"] = True
        BOLLARD_STATE["last_activity"] = "EMERGENCY_ON"
        reply = "Emergency mode activated."

    elif intent == "EMERGENCY_OFF":
        BOLLARD_STATE["emergency"] = False
        BOLLARD_STATE["last_activity"] = "EMERGENCY_OFF"
        reply = "Emergency mode disabled."

    elif intent == "GENERAL_QUESTION":
        reply = reply or "I can answer your question."

    else:
        reply = reply or "I can answer questions and control the bollard."

    return {
        "intent": intent,
        "reply": reply,
        "state": BOLLARD_STATE,
    }