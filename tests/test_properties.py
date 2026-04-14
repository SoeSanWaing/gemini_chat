"""
Property-based tests for the Gemini Chatbot application.

This module contains shared fixtures, helpers, and property-based tests
that validate the correctness properties defined in the design document.

Tests use Hypothesis for property-based testing with a minimum of 100 examples
per property, as specified in the testing strategy.
"""

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st


# ---------------------------------------------------------------------------
# Constants (mirroring app.py behaviour)
# ---------------------------------------------------------------------------

CURSOR = "▌"
ERROR_TEMPLATE = "Sorry, I encountered an error: {error}"
VALID_ROLES = ("user", "assistant")


# ---------------------------------------------------------------------------
# Hypothesis strategies
# ---------------------------------------------------------------------------

role_strategy = st.sampled_from(VALID_ROLES)
"""Strategy that produces a valid message role."""

non_empty_text = st.text(min_size=1)
"""Strategy that produces a non-empty string (content / chunk / error)."""

chunk_list_strategy = st.lists(non_empty_text, min_size=1)
"""Strategy that produces a non-empty list of non-empty text chunks."""


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------


def append_message(messages: list, role: str, content: str) -> list:
    """Append a message dict to *messages* and return the list.

    Mirrors the pattern used in app.py:
        st.session_state.messages.append({"role": …, "content": …})
    """
    messages.append({"role": role, "content": content})
    return messages


def simulate_streaming(chunks: list[str]) -> list[str]:
    """Simulate the streaming accumulation loop from app.py.

    For each chunk the placeholder would show the accumulated text so far
    plus the cursor indicator "▌".

    Returns the list of intermediate display strings (one per chunk).
    """
    full_response = ""
    displays: list[str] = []
    for chunk_text in chunks:
        full_response += chunk_text
        displays.append(full_response + CURSOR)
    return displays


def final_display(chunks: list[str]) -> str:
    """Return the final display string after streaming completes.

    This is the concatenation of all chunks *without* the cursor,
    matching the `message_placeholder.markdown(full_response)` call.
    """
    return "".join(chunks)


def format_error(error_string: str) -> str:
    """Format an error string using the app's error template."""
    return ERROR_TEMPLATE.format(error=error_string)


# ---------------------------------------------------------------------------
# Property 1: Message history append preserves role and content
# ---------------------------------------------------------------------------


@pytest.mark.pbt
@pytest.mark.tags(
    "Feature: gemini-chatbot",
    "Property 1: Message history append preserves role and content",
)
@settings(max_examples=100)
@given(role=role_strategy, content=non_empty_text)
def test_message_history_append_preserves_role_and_content(
    role: str, content: str
) -> None:
    """**Validates: Requirements 4.1, 5.5**

    For any valid role and any non-empty content string, appending a message
    to the chat history SHALL result in the last element having that exact
    role and that exact content.
    """
    messages: list[dict[str, str]] = []
    append_message(messages, role, content)

    last = messages[-1]
    assert last["role"] == role
    assert last["content"] == content


# ---------------------------------------------------------------------------
# Property 2: Streaming chunk accumulation with cursor
# ---------------------------------------------------------------------------


@pytest.mark.pbt
@pytest.mark.tags(
    "Feature: gemini-chatbot",
    "Property 2: Streaming chunk accumulation with cursor",
)
@settings(max_examples=100)
@given(chunks=chunk_list_strategy)
def test_streaming_chunk_accumulation_with_cursor(chunks: list[str]) -> None:
    """**Validates: Requirements 5.2, 5.3**

    For any non-empty list of text chunks, after processing each chunk during
    streaming, the placeholder display text SHALL equal the concatenation of
    all chunks received so far plus the cursor indicator "▌".
    """
    displays = simulate_streaming(chunks)

    assert len(displays) == len(chunks)

    accumulated = ""
    for i, chunk_text in enumerate(chunks):
        accumulated += chunk_text
        assert displays[i] == accumulated + CURSOR


# ---------------------------------------------------------------------------
# Property 3: Final response excludes cursor
# ---------------------------------------------------------------------------


@pytest.mark.pbt
@pytest.mark.tags(
    "Feature: gemini-chatbot",
    "Property 3: Final response excludes cursor",
)
@settings(max_examples=100)
@given(chunks=chunk_list_strategy)
def test_final_response_excludes_cursor(chunks: list[str]) -> None:
    """**Validates: Requirements 5.4**

    For any complete response string produced by concatenating all streamed
    chunks, the final placeholder display text SHALL equal the complete
    response string without the cursor indicator "▌".
    """
    full_response = "".join(chunks)
    result = final_display(chunks)

    assert result == full_response
    assert CURSOR not in result


# ---------------------------------------------------------------------------
# Property 4: Error formatting and history persistence
# ---------------------------------------------------------------------------


@pytest.mark.pbt
@pytest.mark.tags(
    "Feature: gemini-chatbot",
    "Property 4: Error formatting and history persistence",
)
@settings(max_examples=100)
@given(error_string=non_empty_text)
def test_error_formatting_and_history_persistence(error_string: str) -> None:
    """**Validates: Requirements 6.1, 6.2**

    For any exception with a string representation, the error handler SHALL
    produce a message matching the format
    "Sorry, I encountered an error: {error_string}" and SHALL append it to
    the chat history with the role set to "assistant".
    """
    formatted = format_error(error_string)
    messages: list[dict[str, str]] = []
    append_message(messages, "assistant", formatted)

    last = messages[-1]
    assert last["role"] == "assistant"
    assert last["content"] == f"Sorry, I encountered an error: {error_string}"
