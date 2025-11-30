# Voice-Powered E-Commerce Assistant

Welcome to the Voice-Powered E-Commerce Assistant! This project demonstrates a sophisticated voice agent capable of helping users browse products, place orders, and check their order history using natural language. Built with LiveKit, Deepgram, Google Gemini, and Murf AI, it provides a seamless and interactive shopping experience.

## 🚀 Project Overview

This application bridges the gap between traditional e-commerce and voice AI. Instead of clicking through menus, users can simply ask:
- *"Show me all coffee mugs."*
- *"Do you have any black hoodies in size M?"*
- *"I'll take the second one."*
- *"What did I just buy?"*

The agent understands context, manages a product catalog, and persists orders, simulating a real-world shopping assistant.

## 🛠️ Tech Stack

- **Voice Pipeline:** LiveKit Agents (Python)
- **Speech-to-Text (STT):** Deepgram Nova-3
- **Large Language Model (LLM):** Google Gemini 2.5 Flash
- **Text-to-Speech (TTS):** Murf AI (Falcon)
- **Frontend:** Next.js (React) with LiveKit Components
- **Backend Logic:** Python (Product Catalog & Order Management)

## ✨ Key Features

- **Natural Conversation:** Talk to the assistant just like a human sales clerk.
- **Smart Product Search:** Filter by category, price, color, and more.
- **Contextual Ordering:** Understands references like "the first one" or "that red shirt."
- **Order Management:** Places orders and tracks history in a persistent JSON store.
- **Real-time Feedback:** Visual updates on the frontend synchronized with the voice interaction.

## 📦 Installation & Setup

### Prerequisites
- Python 3.10+
- Node.js 18+
- LiveKit Server (Local or Cloud)
- API Keys for Deepgram, Google Gemini, Murf AI, and LiveKit

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd ten-days-of-voice-agents-2025-main
```

### 2. Backend Setup
Navigate to the backend folder and set up the Python environment:
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e .
```

Create a `.env.local` file in the `backend` directory with your keys:
```env
LIVEKIT_URL=...
LIVEKIT_API_KEY=...
LIVEKIT_API_SECRET=...
DEEPGRAM_API_KEY=...
GOOGLE_API_KEY=...
MURF_API_KEY=...
```

### 3. Frontend Setup
Navigate to the frontend folder and install dependencies:
```bash
cd ../frontend
pnpm install
```

Create a `.env.local` file in the `frontend` directory:
```env
LIVEKIT_API_KEY=...
LIVEKIT_API_SECRET=...
NEXT_PUBLIC_LIVEKIT_URL=...
```

## 🏃‍♂️ Running the Application

1. **Start LiveKit Server** (if running locally):
   ```bash
   livekit-server --dev --bind 0.0.0.0
   ```

2. **Start the Voice Agent:**
   ```bash
   # In backend directory
   python src/agent.py dev
   ```

3. **Start the Frontend:**
   ```bash
   # In frontend directory
   pnpm run dev
   ```

4. Open your browser to `http://localhost:3000` (or the port shown in your terminal) and start shopping!

## 🤝 Contributing

Feel free to fork this repository and submit pull requests. Whether it's adding new products, improving the voice prompts, or enhancing the UI, contributions are welcome!

## 📄 License

This project is licensed under the MIT License.
