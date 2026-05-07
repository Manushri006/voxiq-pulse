from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv
import os
import random

# ===== Load ENV =====
load_dotenv()

# ===== API KEY =====
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# ===== FastAPI =====
app = FastAPI()

# ===== CORS =====
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== OpenRouter Client =====
client = OpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1"
)

# ===== Request Model =====
class Message(BaseModel):
    text: str
    state: str = "START"
    score: int = 0

# ===== Keywords =====
GREETING = ["hi", "hello", "hey"]
INTEREST = [
    "yes",
    "interested",
    "join",
    "start",
    "sure",
    "great",
    "okay",
    "ok",
    "thanks",
    "thank you"
]
NEGATIVE = ["not sure", "later", "maybe"]

# ===== AI Response =====
# ===== AI Response =====
def generate_ai_response(user_input, stage):

    prompt = f"""
You are VoxIQ Pulse AI.

You are an intelligent AI sales assistant.

Current Stage: {stage}

Your job:
- Talk like a real human advisor
- Never repeat the same sentence
- Keep replies conversational
- Keep replies under 2 sentences
- Ask meaningful follow-up questions
- Sound confident and professional
- Make the user feel understood
- Avoid robotic wording
- Avoid generic greetings repeatedly
- Give slightly different responses every time

Conversation style:
- Friendly
- Smart
- Persuasive
- Natural

Do NOT:
- Repeat previous replies
- Repeat greetings
- Sound like customer support
- Give long paragraphs
"""

    try:

        completion = client.chat.completions.create(
            model="meta-llama/llama-3.3-70b-instruct:free",
            messages=[
                {
                    "role": "system",
                    "content": prompt
                },
                {
                    "role": "user",
                    "content": user_input
                }
            ],
            temperature=0.8,
            max_tokens=60
        )

        return completion.choices[0].message.content

    except Exception as e:

        print("ERROR:", e)

        fallback = [
            "Can you tell me more?",
            "That sounds interesting.",
            "I’d love to help you get started.",
            "Can I explain how this works?"
        ]

        return random.choice(fallback)

# ===== Main Route =====
@app.post("/respond")
def respond(msg: Message):

    text = msg.text.lower()
    state = msg.state
    score = msg.score

    factors = []

    # ===== FLOW =====
    if state == "START":

        if any(word in text for word in GREETING):
            response = "Hi! Are you looking for a way to earn extra income?"
        else:
            response = generate_ai_response(msg.text, "INTRO")

        next_state = "INTRO"

    elif state == "INTRO":

        if any(word in text for word in INTEREST):
            score += 3
            factors.append("Interest (+3)")

        response = generate_ai_response(msg.text, "EXPLAIN")
        next_state = "EXPLAIN"

    elif state == "EXPLAIN":

        response = generate_ai_response(msg.text, "QUALIFY")
        next_state = "QUALIFY"

    elif state == "QUALIFY":

        if any(word in text for word in INTEREST):
            score += 2
            factors.append("Positive (+2)")

        elif any(word in text for word in NEGATIVE):
            score -= 1
            factors.append("Hesitation (-1)")

        response = generate_ai_response(msg.text, "CLOSE")
        next_state = "CLOSE"

    elif state == "CLOSE":

        response = "Shall I connect you with our team to get started?"
        next_state = "END"

    else:

        response = "Thanks! Our team will contact you soon."
        next_state = "END"

    # ===== Lead Classification =====
    if score >= 4:
        classification = "HOT"

    elif score >= 1:
        classification = "WARM"

    else:
        classification = "COLD"

    return {
        "response": response,
        "state": next_state,
        "score": score,
        "classification": classification,
        "factors": factors
    }