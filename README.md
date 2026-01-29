# Gemini Chatbot with Streamlit

A conversational AI chatbot powered by Google Gemini and built with Streamlit. This application provides a ChatGPT-like interface with streaming responses and conversation history.

## Features

- 💬 Interactive chat interface
- 🔄 Streaming responses from Google Gemini
- 📝 Conversation history maintained during session
- 🎨 Clean and intuitive UI
- 🔒 Secure API key management with environment variables

## Prerequisites

- Python 3.8 or higher
- Anaconda (using `kiro_env` environment)
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

## Installation

1. **Activate your Anaconda environment:**
   ```bash
   conda activate kiro_env
   ```

2. **Navigate to the project directory:**
   ```bash
   cd C:\kiro_projects\Gemini_chat
   ```

3. **Install required packages:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up your API key:**
   - Open the `.env` file
   - Replace `your_api_key_here` with your actual Google Gemini API key
   ```
   GOOGLE_API_KEY=your_actual_api_key_here
   ```

## Usage

1. **Start the Streamlit app:**
   ```bash
   streamlit run app.py
   ```

2. **Open your browser:**
   - The app will automatically open at `http://localhost:8501`
   - If it doesn't open automatically, navigate to the URL shown in your terminal

3. **Start chatting:**
   - Type your message in the chat input at the bottom
   - Press Enter to send
   - Watch as Gemini responds with streaming text

## Project Structure

```
Gemini_chat/
│
├── app.py              # Main Streamlit application
├── .env                # Environment variables (API key)
├── .gitignore          # Git ignore file (excludes .env)
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Configuration

The chatbot uses the `gemini-2.5-flash` model by default. You can modify the model in `app.py`:

```python
model = genai.GenerativeModel('gemini-2.5-flash')
```

### Available Models (2026)

- `gemini-2.5-flash` - Best price-performance (recommended)
- `gemini-2.5-flash-lite` - Fastest, most cost-efficient
- `gemini-2.5-pro` - Advanced thinking model
- `gemini-3-flash-preview` - Most balanced model (preview)
- `gemini-3-pro-preview` - Most intelligent model (preview)

## Security Notes

- ⚠️ **Never commit your `.env` file to GitHub**
- The `.gitignore` file is configured to exclude `.env` automatically
- Keep your API key confidential
- Consider using environment-specific API keys for development and production

## Troubleshooting

**API Key Error:**
- Ensure your `.env` file contains a valid Google Gemini API key
- Check that the `.env` file is in the same directory as `app.py`

**Import Errors:**
- Make sure you've activated the `kiro_env` environment
- Reinstall requirements: `pip install -r requirements.txt`

**Streamlit Not Found:**
- Verify Streamlit installation: `pip show streamlit`
- Reinstall if needed: `pip install streamlit`

## Resources

- [Streamlit Documentation](https://docs.streamlit.io/)
- [Google Gemini API Documentation](https://ai.google.dev/docs)
- [Streamlit Chat Tutorial](https://docs.streamlit.io/develop/tutorials/chat-and-llm-apps/build-conversational-apps)

## License

This project is open source and available for educational purposes.

## Contributing

Feel free to fork this project and submit pull requests for any improvements!
