# 📖 StoryWeaver - Interactive Voice Storyteller

An AI-powered voice-interactive storytelling assistant that narrates engaging stories in real-time. Speak to the assistant and listen as it weaves magical tales just for you!

![StoryWeaver Demo](https://img.shields.io/badge/Status-Active-brightgreen) ![Python](https://img.shields.io/badge/Python-3.8+-blue) ![License](https://img.shields.io/badge/License-MIT-yellow)

## ✨ Features

- **🎤 Voice Input** - Speak naturally to request stories using AssemblyAI's real-time speech recognition
- **🤖 AI Storytelling** - Google Gemini 2.0 Flash generates engaging, interactive stories
- **🗣️ Voice Narration** - Murf AI provides high-quality text-to-speech with natural voices
- **🌐 Multi-Language** - Supports English and Hindi voices
- **💬 Interactive** - Stories are told in chunks, allowing you to guide the narrative
- **🎨 Beautiful UI** - Modern, magical dark theme with animated starfield background

## 🎯 Objective

Create an immersive storytelling experience where users can:
1. Request any type of story (adventure, mystery, fairy tale, sci-fi, etc.)
2. Listen to AI-narrated stories with natural voice synthesis
3. Interact with the story by saying "next", "continue", or giving directions
4. Choose between English and Hindi narration

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| **Backend** | Python, Flask, Flask-SocketIO |
| **Speech-to-Text** | AssemblyAI Real-time API |
| **AI/LLM** | Google Gemini 2.0 Flash |
| **Text-to-Speech** | Murf AI (Falcon model) |
| **Frontend** | HTML5, CSS3, JavaScript |
| **Real-time Communication** | WebSockets |

## 📋 Prerequisites

- Python 3.8+
- API Keys for:
  - [AssemblyAI](https://www.assemblyai.com/) (Speech Recognition)
  - [Google AI Studio](https://aistudio.google.com/) (Gemini LLM)
  - [Murf AI](https://murf.ai/) (Text-to-Speech)

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Sarthakcodes007/Storytelling_Voice_Agent.git
cd Storytelling_Voice_Agent
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 4. Configure API Keys

Create a `.env` file in the `backend` directory:

```env
ASSEMBLYAI_API_KEY=your_assemblyai_key
GOOGLE_API_KEY=your_google_api_key
MURF_API_KEY=your_murf_api_key
```

### 5. Run the Application

```bash
python main.py
```

Open your browser and navigate to: **http://localhost:5000**

## 🎮 How to Use

1. **Allow Microphone Access** - Grant permission when prompted
2. **Choose a Voice** - Select from English or Hindi voices (top-right dropdown)
3. **Start a Story** - Click a story idea button OR click the mic and say:
   - *"Tell me a story about a brave knight"*
   - *"Tell me a bedtime story about animals"*
   - *"Tell me a mystery story"*
4. **Continue the Story** - Say "next", "continue", or give directions like:
   - *"Make it scarier"*
   - *"Add a dragon"*
5. **Listen** - Enjoy the AI-narrated story!

## 📁 Project Structure

```
Storytelling_Voice_Agent/
├── backend/
│   ├── agents/
│   │   ├── asr_agent.py      # AssemblyAI speech recognition
│   │   ├── llm_agent.py      # Google Gemini LLM
│   │   ├── tts_agent.py      # Murf AI text-to-speech
│   │   └── state.py          # Conversation state management
│   ├── static/
│   │   ├── css/style.css     # Magical dark theme
│   │   └── js/app.js         # Frontend logic
│   ├── templates/
│   │   └── index.html        # Main UI
│   ├── main.py               # Flask application
│   ├── requirements.txt      # Python dependencies
│   └── .env                  # API keys (not committed)
└── README.md
```

## 🌍 Supported Languages

| Language | Voices Available |
|----------|------------------|
| 🇺🇸 English | Female (Natalie), Male (Matthew) |
| 🇮🇳 Hindi | Female (Arohi), Male (Aarav) |

## 📸 Screenshots

### Main Interface
The app features a beautiful dark purple theme with animated stars, creating an immersive storytelling atmosphere.

### Story Types
Quick-access buttons for popular story genres:
- ⚔️ Adventure
- 🏰 Fairy Tale
- 🔍 Mystery
- 🌙 Bedtime Story
- 😄 Comedy
- 🚀 Sci-Fi
- 🐉 Fantasy

## ⚠️ Rate Limits

The Google Gemini free tier has rate limits (~15 requests/minute). If you encounter errors, wait a minute and try again.

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- [AssemblyAI](https://www.assemblyai.com/) for real-time speech recognition
- [Google AI](https://ai.google.dev/) for Gemini LLM
- [Murf AI](https://murf.ai/) for natural voice synthesis

---

**Made with ❤️ for storytelling enthusiasts**
