"""
Unit tests for Gemini Chatbot UI and configuration.

These tests verify that app.py correctly configures the Gemini API,
initializes the model, sets up the Streamlit UI, and handles streaming.

Since app.py runs top-level code on import, we mock all external
dependencies (Streamlit, google.generativeai, dotenv, os.getenv)
before executing the module.
"""

import importlib
import sys
import types
from unittest.mock import MagicMock, patch

import pytest


# ---------------------------------------------------------------------------
# Helper: execute app.py with full mocking
# ---------------------------------------------------------------------------


def _build_mock_session_state():
    """Return a dict-like object that supports attribute access and 'in'."""
    state = {}

    class _SessionState:
        def __getattr__(self, name):
            return state.get(name)

        def __setattr__(self, name, value):
            state[name] = value

        def __contains__(self, name):
            return name in state

    return _SessionState(), state


def _run_app(*, prompt_value=None):
    """Execute app.py once with mocks and return captured calls.

    Parameters
    ----------
    prompt_value : str | None
        Value returned by ``st.chat_input``.  ``None`` means no user input.
    """
    # -- session state -------------------------------------------------------
    ss, ss_raw = _build_mock_session_state()

    # -- streamlit mock ------------------------------------------------------
    mock_st = MagicMock()
    mock_st.session_state = ss
    mock_st.chat_input.return_value = prompt_value

    # Make st.cache_resource act as a transparent decorator
    def _cache_resource(func):
        return func
    mock_st.cache_resource = _cache_resource

    # Context-manager helpers for st.chat_message
    cm = MagicMock()
    mock_st.chat_message.return_value.__enter__ = MagicMock(return_value=cm)
    mock_st.chat_message.return_value.__exit__ = MagicMock(return_value=False)

    # st.empty() returns a placeholder with .markdown()
    placeholder = MagicMock()
    mock_st.empty.return_value = placeholder

    # -- google.generativeai mock -------------------------------------------
    mock_genai = MagicMock()
    mock_model_instance = MagicMock()
    mock_genai.GenerativeModel.return_value = mock_model_instance

    # Set up streaming response for when prompt is provided
    if prompt_value is not None:
        chunk = MagicMock()
        chunk.text = "Hello"
        mock_model_instance.generate_content.return_value = [chunk]

    # -- dotenv mock --------------------------------------------------------
    mock_dotenv_module = types.ModuleType("dotenv")
    mock_load_dotenv = MagicMock()
    mock_dotenv_module.load_dotenv = mock_load_dotenv

    # -- os.getenv mock -----------------------------------------------------
    def _getenv(key, *args):
        if key == "GOOGLE_API_KEY":
            return "test-api-key-123"
        return None

    # -- Ensure app module is NOT cached so import runs it exactly once ------
    sys.modules.pop("app", None)

    with patch.dict("sys.modules", {
        "streamlit": mock_st,
        "google.generativeai": mock_genai,
        "google": types.ModuleType("google"),
        "dotenv": mock_dotenv_module,
    }):
        with patch("os.getenv", side_effect=_getenv):
            import app  # noqa: F811 – runs top-level code exactly once

    # Clean up so next test gets a fresh import
    sys.modules.pop("app", None)

    ns = types.SimpleNamespace(
        mock_load_dotenv=mock_load_dotenv,
        mock_genai=mock_genai,
        mock_st=mock_st,
        session_state=ss,
        session_raw=ss_raw,
        mock_model_instance=mock_model_instance,
        placeholder=placeholder,
    )
    return ns


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestAPIConfiguration:
    """Req 1.1 – 1.2: Environment loading and API configuration."""

    def test_load_dotenv_called_on_startup(self):
        """Req 1.1: load_dotenv() is called when the app starts."""
        ns = _run_app()
        ns.mock_load_dotenv.assert_called_once()

    def test_genai_configure_receives_correct_api_key(self):
        """Req 1.2: genai.configure() is called with the GOOGLE_API_KEY."""
        ns = _run_app()
        ns.mock_genai.configure.assert_called_once_with(
            api_key="test-api-key-123"
        )


class TestModelInitialization:
    """Req 1.3 – 1.4: Model creation and caching."""

    def test_model_initialized_with_gemini_2_5_flash(self):
        """Req 1.3: GenerativeModel is created with 'gemini-2.5-flash'."""
        ns = _run_app()
        ns.mock_genai.GenerativeModel.assert_called_once_with(
            "gemini-2.5-flash"
        )

    def test_load_model_uses_cache_resource(self):
        """Req 1.4: load_model is decorated with @st.cache_resource."""
        import ast

        with open("app.py", encoding="utf-8-sig") as f:
            source = f.read()

        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == "load_model":
                decorator_names = []
                for dec in node.decorator_list:
                    if isinstance(dec, ast.Attribute):
                        # e.g. st.cache_resource
                        if isinstance(dec.value, ast.Name):
                            decorator_names.append(
                                f"{dec.value.id}.{dec.attr}"
                            )
                    elif isinstance(dec, ast.Name):
                        decorator_names.append(dec.id)
                assert "st.cache_resource" in decorator_names, (
                    "load_model must be decorated with @st.cache_resource"
                )
                return

        pytest.fail("load_model function not found in app.py")


class TestUILayout:
    """Req 2.1 – 2.3: Page title, caption, and chat input."""

    def test_page_title(self):
        """Req 2.1: Page title is '💬 Gemini Chatbot'."""
        ns = _run_app()
        ns.mock_st.title.assert_called_once_with("💬 Gemini Chatbot")

    def test_page_caption(self):
        """Req 2.2: Caption text is correct."""
        ns = _run_app()
        ns.mock_st.caption.assert_called_once_with(
            "🚀 A Streamlit chatbot powered by Google Gemini"
        )

    def test_chat_input_placeholder(self):
        """Req 2.3: Chat input placeholder is 'What would you like to know?'."""
        ns = _run_app()
        ns.mock_st.chat_input.assert_called_once_with(
            "What would you like to know?"
        )


class TestSessionState:
    """Req 3.1: Session state initialization."""

    def test_empty_session_initializes_messages_to_empty_list(self):
        """Req 3.1: New session initializes messages to []."""
        ns = _run_app()
        assert ns.session_raw.get("messages") == []


class TestStreamingCall:
    """Req 5.1: Streaming generation mode."""

    def test_generate_content_called_with_stream_true(self):
        """Req 5.1: generate_content is called with stream=True."""
        ns = _run_app(prompt_value="Hi there")
        ns.mock_model_instance.generate_content.assert_called_once_with(
            "Hi there", stream=True
        )
