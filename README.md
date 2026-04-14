# Gemini Chatbot with Streamlit

A conversational AI chatbot powered by Google Gemini and built with Streamlit. Features a ChatGPT-like interface with streaming responses and session-based conversation history.

## Features

- 💬 Interactive chat interface
- 🔄 Streaming responses with live cursor indicator
- 📝 Conversation history maintained during session
- 🎨 Clean and intuitive UI
- 🔒 Secure API key management with environment variables
- ✅ Property-based tests and unit tests

## Prerequisites

- Python 3.8+
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

## Setup

1. **Clone the repo:**
   ```bash
   git clone https://github.com/SoeSanWaing/gemini_chat.git
   cd gemini_chat
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   # source venv/bin/activate   # macOS/Linux
   pip install -r requirements.txt
   ```

3. **Set up your API key:**
   ```bash
   cp .env.example .env
   ```
   Then edit `.env` and replace `your_google_api_key_here` with your actual key:
   ```
   GOOGLE_API_KEY=your_actual_api_key_here
   ```

## Usage

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`. Type a message and press Enter to chat with Gemini. Press `Ctrl+C` in the terminal to stop.

## Running Tests

```bash
pytest tests/ -v
```

This runs 13 tests total:
- 4 property-based tests (Hypothesis, 100 examples each) covering message history, streaming, cursor behavior, and error formatting
- 9 unit tests covering API configuration, model initialization, UI layout, session state, and streaming mode

## Project Structure

```
gemini_chat/
├── app.py                # Main Streamlit application
├── .env.example          # Template for environment variables
├── .gitignore            # Git ignore file (excludes .env)
├── requirements.txt      # Python dependencies
├── README.md             # This file
└── tests/
    ├── test_properties.py  # Property-based tests (Hypothesis)
    └── test_unit.py        # Unit tests
```

## Configuration

The chatbot uses `gemini-2.5-flash` by default. You can change the model in `app.py`:

```python
model = genai.GenerativeModel('gemini-2.5-flash')
```

## Security

- Never commit your `.env` file — it's excluded via `.gitignore`
- Use `.env.example` as a template for collaborators

## License

This project is open source and available for educational purposes.
