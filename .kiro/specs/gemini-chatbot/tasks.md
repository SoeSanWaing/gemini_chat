# Implementation Plan: Gemini Chatbot

## Overview

The core chatbot application already exists in `app.py`. This plan focuses on verifying the existing implementation aligns with the spec, adding test infrastructure, and implementing property-based tests to validate correctness properties defined in the design document.

## Tasks

- [x] 1. Verify and align existing implementation with requirements
  - [x] 1.1 Audit `app.py` against requirements and fix any gaps
    - Verify `load_dotenv()` is called at startup (Req 1.1)
    - Verify `genai.configure()` uses `os.getenv("GOOGLE_API_KEY")` (Req 1.2)
    - Verify model is initialized with `'gemini-2.5-flash'` (Req 1.3)
    - Verify `@st.cache_resource` decorator on `load_model` (Req 1.4)
    - Verify page title, caption, and chat input placeholder text (Req 2.1, 2.2, 2.3)
    - Verify session state initialization for empty `messages` list (Req 3.1)
    - Verify chat history rendering loop with correct role and markdown (Req 3.2, 3.3)
    - Verify user message append and display on submit (Req 4.1, 4.2)
    - Verify streaming with `stream=True`, chunk accumulation with cursor "▌", and final render without cursor (Req 5.1–5.5)
    - Verify error handling format and history persistence (Req 6.1, 6.2)
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 3.1, 3.2, 3.3, 4.1, 4.2, 5.1, 5.2, 5.3, 5.4, 5.5, 6.1, 6.2_

  - [x] 1.2 Add `pytest` and `hypothesis` to `requirements.txt`
    - Add `pytest>=7.0.0` and `hypothesis>=6.0.0` to `requirements.txt`
    - _Requirements: Design — Testing Strategy_

- [x] 2. Checkpoint - Verify alignment
  - Ensure existing `app.py` matches all requirements, ask the user if questions arise.

- [x] 3. Implement property-based tests
  - [x] 3.1 Create test file with shared fixtures and helpers
    - Create `tests/test_properties.py` with imports for `pytest`, `hypothesis`, and necessary mocks
    - Set up shared helper functions for message history manipulation and streaming simulation
    - _Requirements: Design — Testing Strategy_

  - [x] 3.2 Write property test for message history append (Property 1)
    - **Property 1: Message history append preserves role and content**
    - Generate random role ("user"/"assistant") and random non-empty content strings
    - Append to a list simulating `st.session_state.messages`
    - Assert the last element has the exact role and content
    - Use `@settings(max_examples=100)`
    - Tag: `Feature: gemini-chatbot, Property 1: Message history append preserves role and content`
    - **Validates: Requirements 4.1, 5.5**

  - [x] 3.3 Write property test for streaming chunk accumulation with cursor (Property 2)
    - **Property 2: Streaming chunk accumulation with cursor**
    - Generate random non-empty lists of text chunks
    - Simulate the accumulation loop, verifying each intermediate display equals concatenation of chunks so far plus "▌"
    - Use `@settings(max_examples=100)`
    - Tag: `Feature: gemini-chatbot, Property 2: Streaming chunk accumulation with cursor`
    - **Validates: Requirements 5.2, 5.3**

  - [x] 3.4 Write property test for final response excluding cursor (Property 3)
    - **Property 3: Final response excludes cursor**
    - Generate random lists of text chunks, concatenate all
    - Verify the final display text equals the full concatenated response without "▌"
    - Use `@settings(max_examples=100)`
    - Tag: `Feature: gemini-chatbot, Property 3: Final response excludes cursor`
    - **Validates: Requirements 5.4**

  - [x] 3.5 Write property test for error formatting and history persistence (Property 4)
    - **Property 4: Error formatting and history persistence**
    - Generate random error strings
    - Format using the error template and append to history with role "assistant"
    - Verify format matches `"Sorry, I encountered an error: {error_string}"` and role is "assistant"
    - Use `@settings(max_examples=100)`
    - Tag: `Feature: gemini-chatbot, Property 4: Error formatting and history persistence`
    - **Validates: Requirements 6.1, 6.2**

- [x] 4. Checkpoint - Run all property tests
  - Ensure all tests pass, ask the user if questions arise.

- [x] 5. Final wiring and validation
  - [x] 5.1 Write unit tests for UI and configuration
    - Test `load_dotenv()` is called on startup
    - Test `genai.configure()` receives correct API key
    - Test model initialized with `'gemini-2.5-flash'`
    - Test `load_model` uses `@st.cache_resource`
    - Test page title, caption, and chat input placeholder text
    - Test empty session initializes `messages` to `[]`
    - Test `generate_content` called with `stream=True`
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 3.1, 5.1_

- [x] 6. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- The existing `app.py` already implements the core functionality; tasks focus on verification and testing
- Property-based tests use Hypothesis with a minimum of 100 examples per property
- Unit tests require mocking Streamlit and Gemini APIs since the app cannot be imported directly without a Streamlit runtime
- All tests run in the Anaconda `kiro_env` environment using `pytest`
