# VoxIQ Pulse

VoxIQ Pulse is an AI-powered conversational lead qualification platform that automates customer engagement using LLMs and conversational AI.

## Features
- Real-time AI conversations
- Lead qualification
- HOT/WARM/COLD scoring
- React frontend
- FastAPI backend
- OpenRouter + Llama 3.3 integration

## Tech Stack
Frontend: React.js
Backend: FastAPI
AI Model: Llama 3.3 via OpenRouter

## Setup Instructions

### Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
### Frontend
cd frontend
npm install
npm start
## Environment Variables

Create .env inside backend:

OPENROUTER_API_KEY=your_api_key
## Future Scope
- Voice AI
- CRM Integration
- WhatsApp Integration
- Analytics Dashboard