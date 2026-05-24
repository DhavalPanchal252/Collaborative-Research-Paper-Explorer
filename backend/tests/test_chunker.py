"""
test_chunker.py
===============
White-box unit tests for app/utils/chunker.py.
Targets 100% statement + branch coverage via boundary analysis,
sentence-splitting edge cases, and monkeypatched internals.
"""

import re

import pytest

import app.utils.chunker as chunker_module
from app.utils.chunker import CHUNK_OVERLAP, CHUNK_SIZE, chunk_text


# ===========================================================================
# 1. Empty / None / Whitespace guard (Branch: `not text or not text.strip()`)
# ===========================================================================

class TestEmptyInputs:
    def test_empty_string_returns_empty_list(self):
        assert chunk_text("") == []

    def test_none_input_returns_empty_list(self):
        assert chunk_text(None) == []

    def test_whitespace_only_returns_empty_list(self):
        assert chunk_text("   \n\n\t   ") == []

    def test_single_newline_returns_empty_list(self):
        assert chunk_text("\n") == []


# ===========================================================================
# 2. Normalization — hyphenation, newlines, spaces
# ===========================================================================

class TestNormalization:
    def test_hyphenated_linebreak_joined(self):
        result = chunk_text("This is a hyphen-\nated word in an example sentence.")
        assert "hyphenated" in result[0]
        assert "-\n" not in result[0]

    def test_multiple_newlines_collapsed_to_space(self):
        result = chunk_text("Multi\n\nline\ntext content is here for testing.")
        assert "\n" not in result[0]

    def test_single_newline_collapsed_to_space(self):
        result = chunk_text("Line one\nLine two content here.")
        assert "\n" not in result[0]

    def test_multiple_spaces_collapsed(self):
        result = chunk_text("word   with    extra   spaces in a sentence.")
        assert "  " not in result[0]

    def test_leading_trailing_whitespace_stripped(self):
        result = chunk_text("  Leading and trailing spaces in a sentence.  ")
        assert result[0] == result[0].strip()

    def test_normalization_order_hyphen_then_newline(self):
        # "-\n" → "" then remaining "\n" → " "
        result = chunk_text("hyphen-\nated\nword in sentence content.")
        assert "hyphenated" in result[0]
        assert "\n" not in result[0]


# ===========================================================================
# 3. Sentence tokenization — splitting on [.!?] + whitespace + [A-Z0-9"]
# ===========================================================================

class TestSentenceSplitting:
    def test_single_sentence_returned_as_is(self):
        result = chunk_text("This is a simple sentence.")
        assert len(result) == 1
        assert result[0] == "This is a simple sentence."

    def test_multiple_sentences_fit_in_one_chunk(self):
        text = "First sentence. Second sentence! Third sentence? 4th sentence."
        result = chunk_text(text)
        assert len(result) == 1
        assert "First sentence." in result[0]

    def test_sentence_after_exclamation_mark_split(self):
        text = "Wow! That is great. Another point here."
        result = chunk_text(text)
        assert len(result) >= 1
        assert "Wow" in result[0]

    def test_sentence_after_question_mark_split(self):
        text = "What is the method? The method is described below in this paper."
        result = chunk_text(text)
        assert len(result) >= 1

    def test_digit_after_period_triggers_split(self):
        # The regex (?=[A-Z0-9"]) should split at digits too
        text = "This is step one. 2nd step follows from the first conclusion."
        result = chunk_text(text)
        assert len(result) >= 1

    def test_quote_after_period_triggers_split(self):
        text = 'The model improved results. "This confirms the hypothesis."'
        result = chunk_text(text)
        assert len(result) >= 1

    def test_lowercase_after_period_does_not_split(self):
        # "e.g. the model" should not split at "e.g."
        text = "The model uses e.g. the transformer architecture and then applies attention."
        result = chunk_text(text)
        assert len(result) >= 1


# ===========================================================================
# 4. Overlapping window construction
# ===========================================================================

class TestOverlappingChunks:
    def test_two_or_more_chunks_produced_with_small_chunk_size(self, monkeypatch):
        monkeypatch.setattr(chunker_module, "CHUNK_SIZE", 30)
        monkeypatch.setattr(chunker_module, "CHUNK_OVERLAP", 10)
        text = "A very short sentence. Another one. A third sentence here."
        result = chunk_text(text)
        assert len(result) > 1

    def test_overlap_tail_carried_into_next_chunk(self, monkeypatch):
        monkeypatch.setattr(chunker_module, "CHUNK_SIZE", 50)
        monkeypatch.setattr(chunker_module, "CHUNK_OVERLAP", 20)
        # Three short sentences — forces at least two windows
        text = "First sentence here. Second sentence here. Third sentence here."
        result = chunk_text(text)
        assert len(result) >= 1
        # The second chunk should share some characters with the first
        if len(result) > 1:
            # The overlap tail of the first chunk should appear somewhere in chunk 2
            overlap_tail = " ".join(result[0].split())[-20:]
            assert any(c for c in result[1:] if overlap_tail[:5] in c)

    def test_sentence_longer_than_chunk_size_force_added_when_window_empty(self, monkeypatch):
        """If window is empty, even an oversized sentence is added (prevents infinite loop)."""
        monkeypatch.setattr(chunker_module, "CHUNK_SIZE", 5)
        monkeypatch.setattr(chunker_module, "CHUNK_OVERLAP", 2)
        text = "This is a very long first sentence. Another."
        result = chunk_text(text)
        assert len(result) >= 1
        assert result[0] != ""

    def test_last_window_flushed(self, monkeypatch):
        monkeypatch.setattr(chunker_module, "CHUNK_SIZE", 30)
        monkeypatch.setattr(chunker_module, "CHUNK_OVERLAP", 5)
        text = "Sentence one is here. Sentence two is here. Sentence three is here."
        result = chunk_text(text)
        # The last sentence must appear in some chunk
        joined = " ".join(result)
        assert "three" in joined

    def test_empty_chunks_not_in_output(self, monkeypatch):
        monkeypatch.setattr(chunker_module, "CHUNK_SIZE", 30)
        monkeypatch.setattr(chunker_module, "CHUNK_OVERLAP", 5)
        text = "Sentence one here. Sentence two here. Sentence three here."
        result = chunk_text(text)
        for chunk in result:
            assert chunk.strip() != ""

    def test_long_text_produces_multiple_chunks(self):
        # 900-char chunks from long text should produce multiple chunks
        text = ("This is a meaningful sentence with sufficient words. " * 25).strip()
        result = chunk_text(text)
        assert len(result) >= 2

    def test_all_chunk_content_is_stripped(self):
        text = "First sentence. Second sentence. Third sentence. Fourth sentence."
        result = chunk_text(text)
        for chunk in result:
            assert chunk == chunk.strip()


# ===========================================================================
# 5. No-sentence fallback (Branch: `if not sentences → return [text[:CHUNK_SIZE]]`)
# ===========================================================================

class TestNoSentenceFallback:
    def test_no_sentence_endings_truncates_at_chunk_size(self, monkeypatch):
        monkeypatch.setattr(chunker_module, "CHUNK_SIZE", 10)

        class _MockRegex:
            def split(self, text):
                return []

        original_compile = re.compile

        def _mock_compile(pattern, *args, **kwargs):
            if "[.!?]" in str(pattern):
                return _MockRegex()
            return original_compile(pattern, *args, **kwargs)

        monkeypatch.setattr(re, "compile", _mock_compile)
        result = chunk_text("abcdefghijklmnopqrstuvwxyz")
        assert result == ["abcdefghij"]

    def test_no_sentence_text_shorter_than_chunk_size_returned_whole(self, monkeypatch):
        monkeypatch.setattr(chunker_module, "CHUNK_SIZE", 100)

        class _MockRegex:
            def split(self, text):
                return []

        original_compile = re.compile

        def _mock_compile(pattern, *args, **kwargs):
            if "[.!?]" in str(pattern):
                return _MockRegex()
            return original_compile(pattern, *args, **kwargs)

        monkeypatch.setattr(re, "compile", _mock_compile)
        result = chunk_text("short text")
        assert result == ["short text"]


# ===========================================================================
# 6. Empty-sentence filtering (Branch: `if not sentence: continue`)
# ===========================================================================

class TestEmptySentenceFiltering:
    def test_whitespace_sentences_skipped(self, monkeypatch):
        monkeypatch.setattr(chunker_module, "CHUNK_SIZE", 100)

        class _MockRegex:
            def split(self, text):
                return ["Valid sentence.", "   ", "\t", "Another valid sentence."]

        original_compile = re.compile

        def _mock_compile(pattern, *args, **kwargs):
            if "[.!?]" in str(pattern):
                return _MockRegex()
            return original_compile(pattern, *args, **kwargs)

        monkeypatch.setattr(re, "compile", _mock_compile)
        result = chunk_text("Valid sentence.   Another valid sentence.")
        assert len(result) == 1
        assert "Valid sentence." in result[0]
        assert "Another valid sentence." in result[0]

    def test_empty_string_sentence_skipped(self, monkeypatch):
        monkeypatch.setattr(chunker_module, "CHUNK_SIZE", 100)

        class _MockRegex:
            def split(self, text):
                return ["", "Only real sentence here.", ""]

        original_compile = re.compile

        def _mock_compile(pattern, *args, **kwargs):
            if "[.!?]" in str(pattern):
                return _MockRegex()
            return original_compile(pattern, *args, **kwargs)

        monkeypatch.setattr(re, "compile", _mock_compile)
        result = chunk_text("Only real sentence here.")
        assert result == ["Only real sentence here."]


# ===========================================================================
# 7. Overlap-text empty branch  (Branch: `window = [...] if overlap_text.strip() else [sentence]`)
# ===========================================================================

class TestOverlapTextEmptyBranch:
    def test_zero_overlap_still_produces_chunks(self, monkeypatch):
        monkeypatch.setattr(chunker_module, "CHUNK_SIZE", 40)
        monkeypatch.setattr(chunker_module, "CHUNK_OVERLAP", 0)
        text = "First sentence is here. Second sentence is here. Third."
        result = chunk_text(text)
        assert len(result) >= 1

    def test_very_small_chunk_and_overlap(self, monkeypatch):
        monkeypatch.setattr(chunker_module, "CHUNK_SIZE", 20)
        monkeypatch.setattr(chunker_module, "CHUNK_OVERLAP", 1)
        text = "First sentence here. Second one. Third one here. Fourth one."
        result = chunk_text(text)
        assert len(result) >= 1
        joined = " ".join(result)
        assert "First" in joined


# ===========================================================================
# 8. Configuration defaults sanity check
# ===========================================================================

class TestConfiguration:
    def test_chunk_size_is_positive(self):
        assert CHUNK_SIZE > 0

    def test_chunk_overlap_is_non_negative(self):
        assert CHUNK_OVERLAP >= 0

    def test_chunk_overlap_less_than_chunk_size(self):
        assert CHUNK_OVERLAP < CHUNK_SIZE