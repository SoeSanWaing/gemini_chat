# Design Document

## Overview

The Gemini Chatbot is a single-page Streamlit application that provides a conversational interface powered by Google's Gemini 2.5 Flash model. The application follows a straightforward request-response pattern: the user types a message, the app sends it to the Gemini API, and the response streams back in real-time with a visual cursor indicator.

The design leverages Streamlit's built-in primitives — `st.session_state` for per-session conversation persistence, `st.cache_resource` for shared model caching, and `st.chat_message` / `st.chat_input` for the chat UI — keeping the implementation contained in a single `app.py` file with no custom backend or database.

### Key Design Decisions

1. **Single-file architecture**: The application is simple enough that splitting into multiple modules adds complexity without benefit. All logic lives in `app.py`.
2. **`st.cache_resource` for model caching**: The `GenerativeModel` instance is expensive to create and thread-safe, making it suitable for Streamlit's global resource cache shared across all sessions and reruns.
3. **Stateless message generation**: Each user message is sent independently to `generate_content()` rather than using Gemini's `ChatSession`. This simplifies the design — conversation context is managed purely on the display side via `st.session_state`, not sent to the API. This means the model does not receive prior conversation context with each request.
4. **Streaming with placeholder pattern**: Uses `st.empty()` to create a mutable placeholder that gets updated with each chunk, providing a smooth streaming experience with a cursor indicator ("▌").

## Architecture

The application follows a linear execution model dictated by Streamlit's rerun-based architecture:

```mermaid
flowchart TD
    A[App Start / Rerun] --> B[Load Environment Variables]
    B --> C[Configure Gemini API]
    C --> D[Load/Cache Model]
    D --> E[Initialize Session State]
    E --> F[Render Chat History]
    F --> G{User Input?}
    G -- No --> H[Wait for Input]
    G -- Yes --> I[Append User Message to History]
    I --> J[Display User Message]
    J --> K[Call Gemini API with Streaming]
    K --> L{Stream Chunk?}
    L -- Yes --> M[Update Placeholder with Chunk + Cursor]
    M --> L
    L -- No / Done --> N[Remove Cursor, Render Final Markdown]
    N --> O[Append Assistant Message to History]
    K -- Exception --> P[Display Error Message]
    P --> O
```

### Component Interaction

```mermaid
sequenceDiagram
    participant User
    participant Streamlit as Streamlit App
    participant SessionState as st.session_state
    participant Cache as st.cache_resource
    participant Gemini as Gemini API

    User->>Streamlit: Opens page
    Streamlit->>Cache: load_model()
    Cache-->>Streamlit: GenerativeModel (cached)
    Streamlit->>SessionState: Init messages = []
    Streamlit->>Streamlit: Render empty chat

    User->>Streamlit: Types message + Enter
    Streamlit->>SessionState: Append {role: "user", content: msg}
    Streamlit->>Streamlit: Display user message
    Streamlit->>Gemini: generate_content(msg, stream=True)
    loop Each chunk
        Gemini-->>Streamlit: chunk.text
        Streamlit->>Streamlit: Update placeholder (text + "▌")
    end
    Streamlit->>Streamlit: Final render (no cursor)
    Streamlit->>SessionState: Append {role: "assistant", content: response}
```

## Components and Interfaces

### 1. Environment and API Configuration

**Responsibility**: Load credentials and configure the Gemini SDK.

| Element | Detail |
|---|---|
| Library | `python-dotenv` |
| Function | `load_dotenv()` — loads `.env` file into `os.environ` |
| API Config | `genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))` |
| Execution | Runs once at module level on each Streamlit rerun |

### 2. Model Initialization (`load_model`)

**Responsibility**: Create and cache the Gemini model instance.

```python
@st.cache_resource
def load_model():
    return genai.GenerativeModel('gemini-2.5-flash')
```

| Property | Value |
|---|---|
| Decorator | `@st.cache_resource` — caches globally across sessions |
| Return type | `genai.GenerativeModel` |
| Thread safety | `GenerativeModel` is stateless for `generate_content` calls; safe to share |
| Cache invalidation | Only on app restart or code change |

### 3. Session State Management

**Responsibility**: Maintain per-session conversation history.

| Key | Type | Default | Purpose |
|---|---|---|---|
| `st.session_state.messages` | `list[dict]` | `[]` | Ordered list of `{"role": str, "content": str}` message objects |

**Message Schema**:
```python
{
    "role": "user" | "assistant",
    "content": str  # Message text or error message
}
```

### 4. Chat UI Components

| Component | Streamlit API | Purpose |
|---|---|---|
| Page title | `st.title("💬 Gemini Chatbot")` | Display app title |
| Caption | `st.caption("🚀 A Streamlit chatbot powered by Google Gemini")` | Display subtitle |
| Chat input | `st.chat_input("What would you like to know?")` | User text input |
| Chat message | `st.chat_message(role)` | Message container with role avatar |
| Markdown render | `st.markdown(content)` | Render message content |
| Streaming placeholder | `st.empty()` | Mutable element for streaming updates |

### 5. Streaming Response Handler

**Responsibility**: Send user message to Gemini, stream the response, handle errors.

**Interface**:
- **Input**: User message string (`prompt`)
- **Output**: Full response string written to placeholder and appended to session state
- **Error handling**: Catches `Exception`, formats error as assistant message

**Streaming Protocol**:
1. Call `model.generate_content(prompt, stream=True)` — returns an iterable of chunks
2. Each `chunk.text` (if not `None`) is appended to `full_response`
3. Placeholder updated with `full_response + "▌"` on each chunk
4. On completion, placeholder updated with `full_response` (no cursor)
5. On exception, `full_response` set to error string

## Data Models

### Message Object

```python
@dataclass
class Message:
    role: str       # "user" or "assistant"
    content: str    # Message text content (plain text or markdown)
```

In practice, this is stored as a plain `dict` in `st.session_state.messages` rather than a dataclass, since Streamlit's session state serialization works naturally with dicts.

### Chat History

- **Type**: `list[dict[str, str]]`
- **Storage**: `st.session_state.messages`
- **Ordering**: Chronological (append-only)
- **Lifecycle**: Created empty on first session access, persists for the duration of the browser session, cleared on page refresh or session disconnect

### Environment Configuration

| Variable | Source | Required | Purpose |
|---|---|---|---|
| `GOOGLE_API_KEY` | `.env` file via `python-dotenv` | Yes | Authenticates requests to Gemini API |


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Message history append preserves role and content

*For any* non-empty string used as a user message and *for any* non-empty string used as an assistant response, appending a message to the chat history with a given role and content SHALL result in the last element of the history list having that exact role and that exact content.

**Validates: Requirements 4.1, 5.5**

### Property 2: Streaming chunk accumulation with cursor

*For any* non-empty list of text chunks, after processing each chunk during streaming, the placeholder display text SHALL equal the concatenation of all chunks received so far plus the cursor indicator "▌".

**Validates: Requirements 5.2, 5.3**

### Property 3: Final response excludes cursor

*For any* complete response string produced by concatenating all streamed chunks, the final placeholder display text SHALL equal the complete response string without the cursor indicator "▌".

**Validates: Requirements 5.4**

### Property 4: Error formatting and history persistence

*For any* exception with a string representation, the error handler SHALL produce a message matching the format `"Sorry, I encountered an error: {error_string}"` and SHALL append it to the chat history with the role set to "assistant".

**Validates: Requirements 6.1, 6.2**

## Error Handling

### API Exception Handling

All calls to `model.generate_content()` are wrapped in a `try/except Exception` block. On failure:

1. The error message is formatted as: `f"Sorry, I encountered an error: {str(e)}"`
2. The formatted message is displayed in the assistant chat message placeholder via `message_placeholder.markdown()`
3. The error message is appended to `st.session_state.messages` with `role: "assistant"` so it persists in the conversation history

### Missing API Key

The current design does not explicitly validate the presence of `GOOGLE_API_KEY` before calling `genai.configure()`. If the key is `None`, the Gemini SDK will raise an error on the first `generate_content()` call, which will be caught by the existing exception handler and displayed to the user.

### Edge Cases

| Scenario | Behavior |
|---|---|
| Empty API key | SDK raises error → caught and displayed |
| Network failure | SDK raises error → caught and displayed |
| Empty chunk (`chunk.text` is `None`) | Skipped via `if chunk.text:` guard |
| Model returns empty response | `full_response` remains `""`, appended as-is |
| Streamlit session disconnect | Session state is garbage collected by Streamlit |

## Testing Strategy

### Unit Tests (Example-Based)

Unit tests cover specific, concrete scenarios using mocks for Streamlit and Gemini APIs:

| Test | Validates |
|---|---|
| `load_dotenv()` is called on startup | Req 1.1 |
| `genai.configure()` receives correct API key | Req 1.2 |
| Model initialized with `'gemini-2.5-flash'` | Req 1.3 |
| `load_model` uses `@st.cache_resource` | Req 1.4 |
| Page title, caption, and chat input have correct text | Req 2.1, 2.2, 2.3 |
| Empty session initializes `messages` to `[]` | Req 3.1 |
| All history messages rendered in order with correct role | Req 3.2, 3.3 |
| User message displayed immediately on submit | Req 4.2 |
| `generate_content` called with `stream=True` | Req 5.1 |

### Property-Based Tests

Property-based tests verify universal properties across randomly generated inputs using [Hypothesis](https://hypothesis.readthedocs.io/) (Python PBT library). Each test runs a minimum of 100 iterations.

| Property | Test Description | Tag |
|---|---|---|
| Property 1 | Generate random role/content pairs, append to history, verify last element matches | `Feature: gemini-chatbot, Property 1: Message history append preserves role and content` |
| Property 2 | Generate random lists of text chunks, simulate accumulation loop, verify each intermediate string equals concat + "▌" | `Feature: gemini-chatbot, Property 2: Streaming chunk accumulation with cursor` |
| Property 3 | Generate random chunk lists, concatenate all, verify final display equals full text without cursor | `Feature: gemini-chatbot, Property 3: Final response excludes cursor` |
| Property 4 | Generate random error strings, format and append, verify format and role | `Feature: gemini-chatbot, Property 4: Error formatting and history persistence` |

### Test Configuration

- **Framework**: `pytest` with `hypothesis` for property-based tests
- **PBT iterations**: Minimum 100 per property (`@settings(max_examples=100)`)
- **Mocking**: `unittest.mock` for Streamlit APIs (`st.session_state`, `st.empty`, `st.markdown`, etc.) and `genai.GenerativeModel`
- **Environment**: Anaconda `kiro_env` environment
