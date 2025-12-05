# Voice Cooking Assistant

A real-time, voice-interactive cooking assistant designed to guide you through recipes step-by-step. This application leverages advanced AI technologies to provide a seamless hands-free cooking experience.

## 🌟 Key Features

*   **Real-time Speech-to-Text (ASR)**: Powered by **AssemblyAI**, enabling instant transcription of your voice commands.
*   **Intelligent Cooking Guide**: Uses **Google Gemini 2.0 Flash** to understand your requests and provide context-aware cooking instructions, ingredient lists, and tips.
*   **🗣️ High-Quality Text-to-Speech (TTS)**: Features **Murf.ai Falcon**, a state-of-the-art streaming TTS model, delivering ultra-realistic and low-latency voice responses. *Experience the difference with natural-sounding speech that makes following instructions a breeze.*
*   **Real-time Audio Streaming**: Built with **Flask-SocketIO** for low-latency, bidirectional audio streaming between the client and server.
*   **Interactive Workflow**: The assistant is designed to break down recipes into manageable steps (Ingredients -> First Steps -> Continue -> Finish), ensuring you never get overwhelmed.

## 🛠️ Prerequisites

*   **Python 3.8+**
*   **API Keys**: You will need valid API keys for the following services:
    *   [AssemblyAI](https://www.assemblyai.com/) (for ASR)
    *   [Google AI Studio](https://aistudio.google.com/) (for Gemini LLM)
    *   [Murf.ai](https://murf.ai/) (for Falcon TTS)

## 🚀 Installation

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd voice-cooking-assistant
    ```

2.  **Create and activate a virtual environment**:
    ```bash
    # Windows
    python -m venv venv
    venv\Scripts\activate

    # macOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r backend/requirements.txt
    ```

## ⚙️ Configuration

1.  Navigate to the `backend` directory:
    ```bash
    cd backend
    ```

2.  Create a `.env` file in the `backend` directory.

3.  Add your API keys to the `.env` file:
    ```env
    ASSEMBLYAI_API_KEY=your_assemblyai_api_key
    GOOGLE_API_KEY=your_google_api_key
    MURF_API_KEY=your_murf_api_key
    ```
    *Note: Ensure your Murf API key has access to the Falcon model (usually starts with `ap2_`).*

## ▶️ Usage

1.  **Start the Flask server**:
    Make sure you are in the `backend` directory and your virtual environment is activated.
    ```bash
    python main.py
    ```

2.  **Access the Application**:
    Open your web browser and navigate to:
    ```
    http://localhost:5000
    ```

3.  **Start Cooking!**:
    *   Allow microphone access when prompted.
    *   Say "Hello" or ask "How do I make [recipe name]?" to start.
    *   Follow the assistant's prompts. You can say "next", "done", or "ready" to move through the cooking steps.

## 📂 Project Structure

```
voice-cooking-assistant/
├── backend/
│   ├── agents/
│   │   ├── asr_agent.py    # AssemblyAI streaming ASR implementation
│   │   ├── llm_agent.py    # Google Gemini LLM wrapper
│   │   ├── tts_agent.py    # Murf Falcon TTS streaming implementation
│   │   └── state.py        # Conversation state management
│   ├── static/             # Static assets (audio, css, js)
│   ├── templates/          # HTML templates
│   ├── main.py             # Main Flask application entry point
│   ├── requirements.txt    # Python dependencies
│   └── .env                # Environment variables (not committed)
├── frontend/               # Frontend source files (if applicable)
└── README.md               # Project documentation
```

## 📝 Notes

*   **Murf Falcon TTS**: This project is specifically optimized to use Murf's Falcon model for the best voice experience. If the Murf API key is missing or invalid, the system will fallback to `gTTS` (Google Text-to-Speech), which is functional but less natural.
*   **Microphone**: A working microphone is required for voice interaction.
