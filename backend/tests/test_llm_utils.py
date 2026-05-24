import pytest
import sys
from unittest.mock import MagicMock

# Mock out external LLM dependencies that are imported via __init__.py 
# but are not actually used by the utility functions we are testing.
sys.modules['google'] = MagicMock()
sys.modules['google.genai'] = MagicMock()
sys.modules['google.genai.types'] = MagicMock()
sys.modules['google.genai.errors'] = MagicMock()
sys.modules['groq'] = MagicMock()
sys.modules['dotenv'] = MagicMock()
sys.modules['ollama'] = MagicMock()

from app.services.llm.llm_utils import (
    is_casual,
    get_casual_reply,
    detect_intent,
    is_followup,
    _assess_context,
    _format_history,
    build_prompt,
    build_explain_prompt,
    _CASUAL_REPLIES
)

def test_is_casual():
    # Question words should return False
    assert is_casual("what is ok") is False
    assert is_casual("explain thanks") is False
    
    # Exact matches
    assert is_casual("ok") is True
    assert is_casual("got it") is True
    assert is_casual("OKAY") is True
    
    # Regex matches
    assert is_casual("thanks.") is True
    assert is_casual("nice!!") is True
    assert is_casual("great.") is True
    
    # Non-casual
    assert is_casual("some random text") is False
    assert is_casual("") is False

def test_get_casual_reply():
    reply0 = get_casual_reply(0)
    reply1 = get_casual_reply(1)
    
    assert reply0 == _CASUAL_REPLIES[0]
    assert reply1 == _CASUAL_REPLIES[1]
    
    # Wrap around
    reply_wrap = get_casual_reply(len(_CASUAL_REPLIES))
    assert reply_wrap == _CASUAL_REPLIES[0]

def test_detect_intent():
    assert detect_intent("make it brief") == "brief"
    assert detect_intent("in very detailed format") == "detailed"
    assert detect_intent("explain simply") == "simple"
    assert detect_intent("what is the method") == "method"
    assert detect_intent("show results") == "results"
    assert detect_intent("what is this concept") == "concept"
    assert detect_intent("summary of this") == "summary"
    assert detect_intent("random query here") == "general"

def test_is_followup():
    # Contains follow-up words
    assert is_followup("expand on it") is True
    assert is_followup("what about that?") is True
    assert is_followup("continue please") is True
    
    # Does not contain follow-up words
    assert is_followup("what is the paper about") is False
    assert is_followup("explain the method") is False

def test_assess_context():
    # Empty
    assert _assess_context("") == (True, "")
    assert _assess_context(None) == (True, "")
    
    # Weak context (< 150 chars)
    weak_ctx = "This is weak context."
    is_weak, ctx = _assess_context(weak_ctx)
    assert is_weak is True
    assert ctx == weak_ctx
    
    # Strong context (> 150 chars)
    strong_ctx = "A" * 160
    is_weak, ctx = _assess_context(strong_ctx)
    assert is_weak is False
    assert ctx == strong_ctx

def test_format_history():
    # Empty history
    assert _format_history([]) == ""
    assert _format_history(None) == ""
    
    # Normal history
    history = [
        {"role": "user", "content": "Question 1"},
        {"role": "assistant", "content": "Answer 1"}
    ]
    formatted = _format_history(history)
    assert "User: Question 1" in formatted
    assert "Assistant: Answer 1" in formatted
    assert "--- CONVERSATION HISTORY" in formatted
    
    # Long individual turn truncation (> 400 chars)
    long_content = "A" * 500
    long_history = [{"role": "user", "content": long_content}]
    formatted_long = _format_history(long_history)
    assert len(formatted_long) < 600
    assert "..." in formatted_long
    
    # Budget cap (_MAX_HISTORY_CHARS = 1200)
    # We will create many messages to trigger the budget break
    huge_history = [{"role": "user", "content": "B" * 300} for _ in range(10)]
    formatted_huge = _format_history(huge_history)
    # Ensure it didn't include all 10 messages (300 * 10 = 3000 chars > 1200)
    # Actually, lines budget checks before adding.
    assert len(formatted_huge) > 0
    assert len(formatted_huge) < 2000 # Just rough boundary check
    
    # Only budget exceeded, lines empty (impossible since individual max is 400 < 1200)
    # So we don't need to force 'if not lines' branch because lines is always at least 1 
    # if budget is hit after 1st message.
    
    # Actually, we CAN force it by monkeypatching the _MAX_HISTORY_CHARS to be tiny
    import app.services.llm.llm_utils as utils_mod
    original_max = utils_mod._MAX_HISTORY_CHARS
    try:
        utils_mod._MAX_HISTORY_CHARS = 5
        formatted_tiny = _format_history([{"role": "user", "content": "Hello"}])
        assert formatted_tiny == ""
    finally:
        utils_mod._MAX_HISTORY_CHARS = original_max

def test_build_prompt():
    # 1. Weak context + Not Followup
    prompt1 = build_prompt("what is transformer?", "short", [])
    assert "not directly available" in prompt1
    assert "RULES:" in prompt1
    assert "FOLLOW-UP DETECTED" not in prompt1
    
    # 2. Strong context + Followup
    history = [{"role": "user", "content": "hello"}]
    prompt2 = build_prompt("expand on it", "A" * 200, history)
    assert "BEGIN CONTEXT" in prompt2
    assert "FOLLOW-UP DETECTED" in prompt2
    assert "User: hello" in prompt2

def test_build_explain_prompt():
    selected = "This is a selected text."
    prompt = build_explain_prompt(selected)
    assert selected in prompt
    assert "simple, plain English" in prompt
    assert "RULES:" in prompt
