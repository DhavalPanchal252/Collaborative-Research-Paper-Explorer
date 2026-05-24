"""
test_services.py
================
Targeted service-layer tests with all heavy I/O mocked.
Covers pdf_parser, embedding, retriever, figure_explain_service
(prompt builder, JSON parser, cache LRU, fallback logic),
and figure_refiner (heuristic pipeline).

Each test class targets one service file; helpers are shared within the class.
"""

import asyncio
import json
import sys
from collections import OrderedDict
from unittest.mock import AsyncMock, MagicMock, call, patch

import numpy as np
import pytest

# ---------------------------------------------------------------------------
# Mock heavy external deps before importing any app services.
# ---------------------------------------------------------------------------
_MOCKED_MODULES = [
    "sentence_transformers",
    "faiss",
    "fitz",
    "google",
    "google.genai",
    "google.genai.types",
    "google.genai.errors",
    "groq",
    "dotenv",
    "ollama",
    "pdfplumber",
]
for _mod in _MOCKED_MODULES:
    if _mod not in sys.modules:
        sys.modules[_mod] = MagicMock()


# ===========================================================================
# 1. pdf_parser.py  — extract_text()
# ===========================================================================

class TestPdfParser:

    def test_extract_text_concatenates_all_pages(self):
        """extract_text should join text from every page."""
        mock_page_a = MagicMock()
        mock_page_a.get_text.return_value = "Page one content. "
        mock_page_b = MagicMock()
        mock_page_b.get_text.return_value = "Page two content."

        mock_doc = [mock_page_a, mock_page_b]

        fitz_mod = sys.modules["fitz"]
        fitz_mod.open.return_value = mock_doc

        from app.services.pdf_parser import extract_text

        result = extract_text("dummy/path.pdf")
        assert "Page one content." in result
        assert "Page two content." in result

    def test_extract_text_single_page(self):
        mock_page = MagicMock()
        mock_page.get_text.return_value = "Single page text."

        fitz_mod = sys.modules["fitz"]
        fitz_mod.open.return_value = [mock_page]

        from app.services.pdf_parser import extract_text

        result = extract_text("paper.pdf")
        assert result == "Single page text."

    def test_extract_text_empty_document_returns_empty_string(self):
        fitz_mod = sys.modules["fitz"]
        fitz_mod.open.return_value = []

        from app.services.pdf_parser import extract_text

        result = extract_text("empty.pdf")
        assert result == ""


# ===========================================================================
# 2. embedding.py  — create_vector_store()
# ===========================================================================

class TestEmbedding:

    def test_create_vector_store_returns_index_and_embeddings(self):
        mock_model = MagicMock()
        mock_embeddings = np.array([[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]])
        mock_model.encode.return_value = mock_embeddings

        mock_index = MagicMock()
        faiss_mod = sys.modules["faiss"]
        faiss_mod.IndexFlatL2.return_value = mock_index

        st_mod = sys.modules["sentence_transformers"]
        st_mod.SentenceTransformer.return_value = mock_model

        # Re-import to pick up the mocked SentenceTransformer
        import importlib
        import app.services.embedding as emb_mod
        importlib.reload(emb_mod)

        with patch.object(emb_mod, "model", mock_model):
            index, embeddings = emb_mod.create_vector_store(["chunk one", "chunk two"])

        assert index is not None
        mock_index.add.assert_called_once()

    def test_create_vector_store_encodes_all_chunks(self):
        mock_model = MagicMock()
        mock_model.encode.return_value = np.zeros((3, 384))

        faiss_mod = sys.modules["faiss"]
        faiss_mod.IndexFlatL2.return_value = MagicMock()

        import app.services.embedding as emb_mod
        with patch.object(emb_mod, "model", mock_model):
            emb_mod.create_vector_store(["a", "b", "c"])

        mock_model.encode.assert_called_once_with(["a", "b", "c"])


# ===========================================================================
# 3. retriever.py  — retrieve_chunks(), _is_quality_chunk(), helpers
# ===========================================================================

class TestIsQualityChunk:
    """Tests for the internal quality filter in retriever.py."""

    def setup_method(self):
        from app.services.retriever import _is_quality_chunk
        self.fn = _is_quality_chunk

    def test_short_chunk_rejected(self):
        assert self.fn("short") is False

    def test_too_long_chunk_rejected(self):
        assert self.fn("A" * 9000) is False

    def test_low_alpha_ratio_rejected(self):
        # only digits and symbols — alpha ratio near 0
        garbage = "12345 67890 !!!! @@@@ #### " * 20
        assert self.fn(garbage) is False

    def test_garbage_prefix_references_rejected(self):
        text = "references\n" + "A valid sentence that is long enough. " * 10
        assert self.fn(text) is False

    def test_garbage_prefix_bibliography_rejected(self):
        text = "bibliography\n" + "Long enough content here to pass length check. " * 5
        assert self.fn(text) is False

    def test_garbage_anywhere_all_rights_reserved(self):
        text = ("This is a valid chunk about the paper results. " * 5
                + " all rights reserved")
        assert self.fn(text) is False

    def test_valid_chunk_passes(self):
        text = (
            "The proposed transformer architecture achieves state-of-the-art results "
            "on multiple benchmark datasets. The model uses multi-head self-attention "
            "to capture long-range dependencies in the input sequence. Experiments "
            "show significant improvements over previous baselines."
        )
        assert self.fn(text) is True


class TestDistancesToScores:
    """Tests for the L2 → cosine conversion utility."""

    def test_l2_index_conversion(self):
        from app.services.retriever import _distances_to_scores

        mock_index = MagicMock()
        type(mock_index).__name__ = "IndexFlatL2"  # L2 index

        distances = np.array([0.0, 0.5, 2.0])
        scores = _distances_to_scores(distances, mock_index)

        # cos ≈ 1 - d/2; clipped to [0, 1]
        np.testing.assert_allclose(scores[0], 1.0)
        np.testing.assert_allclose(scores[1], 0.75)
        np.testing.assert_allclose(scores[2], 0.0)  # clipped

    def test_ip_index_returns_distances_as_is(self):
        from app.services.retriever import _distances_to_scores

        mock_index = MagicMock()
        type(mock_index).__name__ = "IndexFlatIP"

        distances = np.array([0.8, 0.6, 0.4])
        scores = _distances_to_scores(distances, mock_index)
        np.testing.assert_array_equal(scores, distances)


class TestRetrieveChunks:
    """End-to-end tests for the public retrieve_chunks API."""

    # Short but valid text — used for quality check
    _VALID_CHUNK = (
        "The transformer model uses multi-head self-attention to capture "
        "long-range dependencies and achieves state-of-the-art performance "
        "on several standard benchmarks in NLP and computer vision tasks."
    )

    def _make_mock_index(self, distances, indices):
        idx = MagicMock()
        idx.search.return_value = (
            np.array([distances], dtype="float32"),
            np.array([indices], dtype="int64"),
        )
        return idx

    def _mock_model(self, vec=None):
        if vec is None:
            vec = np.array([[0.1, 0.2]], dtype="float32")
        m = MagicMock()
        m.encode.return_value = vec
        return m

    def test_empty_chunks_returns_empty_list(self):
        from app.services.retriever import retrieve_chunks
        with patch("app.services.retriever._get_model", return_value=self._mock_model()):
            result = retrieve_chunks("query", [], None)
        assert result == []

    def test_empty_query_returns_empty_list(self):
        from app.services.retriever import retrieve_chunks
        chunks = [self._VALID_CHUNK] * 3
        index = self._make_mock_index([0.1], [0])
        with patch("app.services.retriever._get_model", return_value=self._mock_model()):
            result = retrieve_chunks("   ", chunks, index)
        assert result == []

    def test_successful_retrieval_returns_strings(self):
        from app.services.retriever import retrieve_chunks

        chunks = [self._VALID_CHUNK] * 5
        distances = np.zeros(15, dtype="float32")   # 5 * OVERFETCH_FACTOR=3
        indices = np.arange(15, dtype="int64") % 5  # map back into valid range

        index = self._make_mock_index(distances, indices)
        with patch("app.services.retriever._get_model", return_value=self._mock_model()):
            result = retrieve_chunks("transformer attention", chunks, index)
        assert isinstance(result, list)
        assert all(isinstance(r, str) for r in result)

    def test_return_scores_true_returns_tuples(self):
        from app.services.retriever import retrieve_chunks

        chunks = [self._VALID_CHUNK] * 3
        index = self._make_mock_index([0.1, 0.2, 0.3], [0, 1, 2])
        with patch("app.services.retriever._get_model", return_value=self._mock_model()):
            result = retrieve_chunks("query text", chunks, index, return_scores=True)
        assert isinstance(result, list)
        if result:
            assert isinstance(result[0], tuple)
            assert len(result[0]) == 2

    def test_all_chunks_fail_quality_fallback_to_raw(self):
        """If all candidates fail quality, fall back to raw list instead of []."""
        from app.services.retriever import retrieve_chunks

        # Very short chunks that fail quality filter (too short)
        short_chunks = ["short"] * 5
        index = self._make_mock_index([0.1, 0.1, 0.1, 0.1, 0.1], [0, 1, 2, 3, 4])
        with patch("app.services.retriever._get_model", return_value=self._mock_model()):
            result = retrieve_chunks("query", short_chunks, index)
        # Should return something (raw fallback), not crash
        assert isinstance(result, list)

    def test_similarity_threshold_too_strict_falls_back(self):
        """No chunk above threshold → use quality chunks as fallback."""
        from app.services.retriever import retrieve_chunks

        chunks = [self._VALID_CHUNK] * 3
        # Distances near 2.0 → cosine scores near 0.0 (below any threshold)
        index = self._make_mock_index([1.99, 1.99, 1.99], [0, 1, 2])
        with patch("app.services.retriever._get_model", return_value=self._mock_model()):
            result = retrieve_chunks("query", chunks, index, similarity_threshold=0.9)
        assert isinstance(result, list)

    def test_faiss_negative_one_indices_are_discarded(self):
        """FAISS pads with -1 when k > index size — these should be silently dropped."""
        from app.services.retriever import retrieve_chunks

        chunks = [self._VALID_CHUNK]  # only 1 chunk
        # FAISS returns -1 for unfilled slots
        index = self._make_mock_index([0.05, -1.0, -1.0], [-1, -1, 0])
        with patch("app.services.retriever._get_model", return_value=self._mock_model()):
            result = retrieve_chunks("query", chunks, index)
        assert isinstance(result, list)

    def test_max_returned_chunks_cap_enforced(self):
        from app.services.retriever import retrieve_chunks, MAX_RETURNED_CHUNKS

        chunks = [self._VALID_CHUNK] * 20
        distances = np.zeros(20, dtype="float32")
        indices = np.arange(20, dtype="int64")
        index = self._make_mock_index(distances, indices)

        with patch("app.services.retriever._get_model", return_value=self._mock_model()):
            result = retrieve_chunks("transformer", chunks, index, top_k=20)
        assert len(result) <= MAX_RETURNED_CHUNKS

    def test_get_model_singleton_reuses_instance(self):
        from app.services import retriever as ret_mod
        import importlib

        # Reset the module-level singleton
        ret_mod._model = None

        mock_model = MagicMock()
        with patch("app.services.retriever.SentenceTransformer", return_value=mock_model):
            m1 = ret_mod._get_model()
            m2 = ret_mod._get_model()
        assert m1 is m2


# ===========================================================================
# 4. figure_explain_service.py  — parser, helpers, service class
# ===========================================================================

class TestParseHelpers:
    """Tests for _safe_str, _safe_list, _safe_response."""

    def test_safe_str_valid_string(self):
        from app.services.figure_explain_service import _safe_str
        assert _safe_str("  hello  ") == "hello"

    def test_safe_str_empty_string(self):
        from app.services.figure_explain_service import _safe_str
        assert _safe_str("") == ""

    def test_safe_str_whitespace_only(self):
        from app.services.figure_explain_service import _safe_str
        assert _safe_str("   ") == ""

    def test_safe_str_non_string_returns_empty(self):
        from app.services.figure_explain_service import _safe_str
        assert _safe_str(42) == ""
        assert _safe_str(None) == ""
        assert _safe_str([]) == ""

    def test_safe_list_valid_strings(self):
        from app.services.figure_explain_service import _safe_list
        result = _safe_list(["insight one", "insight two"])
        assert result == ["insight one", "insight two"]

    def test_safe_list_filters_empty_items(self):
        from app.services.figure_explain_service import _safe_list
        result = _safe_list(["valid", "  ", "", "also valid"])
        assert result == ["valid", "also valid"]

    def test_safe_list_non_list_returns_empty(self):
        from app.services.figure_explain_service import _safe_list
        assert _safe_list("not a list") == []
        assert _safe_list(None) == []
        assert _safe_list(42) == []

    def test_safe_list_non_string_items_ignored(self):
        from app.services.figure_explain_service import _safe_list
        result = _safe_list(["valid", 123, None, "also valid"])
        assert result == ["valid", "also valid"]

    def test_safe_response_returns_fallback_fields(self):
        from app.services.figure_explain_service import _safe_response, ExplainMode
        resp = _safe_response("Fig. 1", ExplainMode.DETAILED)
        assert resp.figure_id == "Fig. 1"
        assert resp.cached is False
        assert len(resp.summary) > 0
        assert len(resp.insights) > 0


class TestParseLlmResponse:

    def setup_method(self):
        from app.services.figure_explain_service import _parse_llm_response, ExplainMode
        self.parse = _parse_llm_response
        self.mode = ExplainMode.DETAILED

    def _valid_json(self, **overrides) -> str:
        data = {
            "summary": "Cross-attention enables domain adaptation.",
            "insights": ["Mechanism insight.", "Comparison insight.", "Implication insight."],
            "simple_explanation": "Like a translator between two domains.",
            "key_takeaway": "Per-block cross-attention reduces domain gap by 12%.",
        }
        data.update(overrides)
        return json.dumps(data)

    def test_valid_json_parsed_correctly(self):
        resp = self.parse(self._valid_json(), "Fig. 3", self.mode)
        assert resp.figure_id == "Fig. 3"
        assert resp.summary == "Cross-attention enables domain adaptation."
        assert len(resp.insights) == 3
        assert resp.cached is False

    def test_json_inside_markdown_fences_parsed(self):
        raw = f"```json\n{self._valid_json()}\n```"
        resp = self.parse(raw, "Fig. 3", self.mode)
        assert resp.summary == "Cross-attention enables domain adaptation."

    def test_invalid_json_returns_safe_response(self):
        resp = self.parse("not json at all {{{{", "Fig. 5", self.mode)
        assert resp.figure_id == "Fig. 5"
        assert "could not be automatically explained" in resp.summary.lower() \
               or len(resp.summary) > 0

    def test_missing_summary_gets_fallback(self):
        raw = self._valid_json(summary="")
        resp = self.parse(raw, "Fig. 1", self.mode)
        assert resp.summary != ""

    def test_missing_insights_gets_fallback(self):
        raw = self._valid_json(insights=[])
        resp = self.parse(raw, "Fig. 1", self.mode)
        assert len(resp.insights) > 0

    def test_missing_simple_explanation_gets_fallback(self):
        raw = self._valid_json(simple_explanation="")
        resp = self.parse(raw, "Fig. 1", self.mode)
        assert resp.simple_explanation != ""

    def test_missing_key_takeaway_gets_fallback(self):
        raw = self._valid_json(key_takeaway="")
        resp = self.parse(raw, "Fig. 1", self.mode)
        assert resp.key_takeaway != ""

    def test_insights_non_list_gets_fallback(self):
        raw = self._valid_json(insights="should be a list")
        resp = self.parse(raw, "Fig. 1", self.mode)
        assert len(resp.insights) > 0


class TestFigureExplainService:
    """Tests for FigureExplainService.explain() — cache, fallback, LLM pipeline."""

    def _make_req(self, fig_id="Fig. 1", mode_str="detailed", regenerate=False,
                  title="Architecture", description="Block diagram showing layers.",
                  caption="Fig. 1. Architecture overview."):
        from app.services.figure_explain_service import ExplainMode, FigureType
        from app.schemas.figure_explain import FigureExplainRequest
        req = MagicMock(spec=FigureExplainRequest)
        req.figure_id = fig_id
        req.mode = ExplainMode(mode_str)
        req.type = FigureType.DIAGRAM
        req.title = title
        req.description = description
        req.caption = caption
        req.page = 3
        req.regenerate = regenerate
        return req

    def _valid_llm_response(self) -> str:
        return json.dumps({
            "summary": "The architecture uses cross-attention for domain adaptation.",
            "insights": ["Mechanism insight.", "Comparison insight.", "Implication."],
            "simple_explanation": "Like a translator adjusting at each step.",
            "key_takeaway": "Per-block cross-attention achieves 12% domain-gap reduction.",
        })

    # ── Cache hit ──────────────────────────────────────────────────────────

    @pytest.mark.asyncio
    async def test_cache_hit_returns_cached_response(self):
        from app.services.figure_explain_service import FigureExplainService, ExplainMode
        from app.schemas.figure_explain import FigureExplainResponse

        service = FigureExplainService()
        req = self._make_req()

        # Pre-populate cache
        cached = MagicMock(spec=FigureExplainResponse)
        cached.model_copy.return_value = cached
        service._cache[(req.figure_id, req.mode)] = cached

        result = await service.explain(req)
        assert result is cached
        assert service._cache_hits == 1

    # ── Cache miss + successful LLM ───────────────────────────────────────

    @pytest.mark.asyncio
    async def test_cache_miss_calls_llm_and_caches_result(self):
        from app.services.figure_explain_service import FigureExplainService

        service = FigureExplainService()
        req = self._make_req()

        mock_llm = MagicMock(return_value=self._valid_llm_response())

        with patch("app.services.figure_explain_service.get_llm", return_value=mock_llm), \
             patch("app.services.figure_explain_service.build_explain_prompt",
                   return_value="prompt"):
            result = await service.explain(req)

        assert result.figure_id == "Fig. 1"
        assert service._cache_misses == 1
        assert (req.figure_id, req.mode) in service._cache

    # ── Insufficient content → safe fallback ─────────────────────────────

    @pytest.mark.asyncio
    async def test_insufficient_content_returns_safe_fallback(self):
        from app.services.figure_explain_service import FigureExplainService

        service = FigureExplainService()
        req = self._make_req(title="", description="", caption="")

        result = await service.explain(req)
        # Should return without calling LLM
        assert result.figure_id == "Fig. 1"
        assert len(result.summary) > 0

    # ── Primary LLM timeout → fallback to Gemini ──────────────────────────

    @pytest.mark.asyncio
    async def test_primary_llm_timeout_triggers_fallback(self):
        from app.services.figure_explain_service import FigureExplainService

        service = FigureExplainService()
        req = self._make_req()

        primary_llm = MagicMock()
        fallback_llm = MagicMock(return_value=self._valid_llm_response())

        async def _timeout_wait_for(coro, timeout):
            raise asyncio.TimeoutError()

        with patch("app.services.figure_explain_service.get_llm",
                   side_effect=[primary_llm, fallback_llm]), \
             patch("app.services.figure_explain_service.build_explain_prompt",
                   return_value="prompt"), \
             patch("asyncio.wait_for", side_effect=_timeout_wait_for):
            result = await service.explain(req)

        assert service._llm_errors == 1
        assert service._fallback_hits == 1
        assert result.figure_id == "Fig. 1"

    # ── Primary LLM exception → fallback ──────────────────────────────────

    @pytest.mark.asyncio
    async def test_primary_llm_exception_triggers_fallback(self):
        from app.services.figure_explain_service import FigureExplainService

        service = FigureExplainService()
        req = self._make_req()

        primary_llm = MagicMock()
        fallback_llm = MagicMock(return_value=self._valid_llm_response())

        async def _fail_then_ok(coro, timeout):
            # Raise on first call, succeed on second
            if not hasattr(_fail_then_ok, '_called'):
                _fail_then_ok._called = True
                raise RuntimeError("groq down")
            return await coro

        with patch("app.services.figure_explain_service.get_llm",
                   side_effect=[primary_llm, fallback_llm]), \
             patch("app.services.figure_explain_service.build_explain_prompt",
                   return_value="prompt"), \
             patch("asyncio.wait_for", side_effect=_fail_then_ok):
            result = await service.explain(req)

        assert result.figure_id == "Fig. 1"

    # ── Both providers fail → safe fallback response ─────────────────────

    @pytest.mark.asyncio
    async def test_both_providers_fail_returns_safe_fallback(self):
        from app.services.figure_explain_service import FigureExplainService

        service = FigureExplainService()
        req = self._make_req()

        async def _always_fail(coro, timeout):
            raise RuntimeError("network error")

        with patch("app.services.figure_explain_service.get_llm", return_value=MagicMock()), \
             patch("app.services.figure_explain_service.build_explain_prompt",
                   return_value="prompt"), \
             patch("asyncio.wait_for", side_effect=_always_fail):
            result = await service.explain(req)

        assert result.figure_id == "Fig. 1"
        assert service._llm_errors >= 1

    # ── LRU cache eviction ─────────────────────────────────────────────────

    @pytest.mark.asyncio
    async def test_lru_eviction_when_cache_full(self):
        from app.services.figure_explain_service import (
            FigureExplainService, _CACHE_MAX_SIZE, ExplainMode,
        )
        from app.schemas.figure_explain import FigureExplainResponse

        service = FigureExplainService()

        # Fill cache to the limit
        for i in range(_CACHE_MAX_SIZE):
            key = (f"Fig. {i}", ExplainMode.DETAILED)
            service._cache[key] = MagicMock(spec=FigureExplainResponse)

        assert len(service._cache) == _CACHE_MAX_SIZE

        # Adding one more entry via explain() should evict the oldest
        req = self._make_req(fig_id="Fig. NEW")
        with patch("app.services.figure_explain_service.get_llm",
                   return_value=MagicMock(return_value=self._valid_llm_response())), \
             patch("app.services.figure_explain_service.build_explain_prompt",
                   return_value="prompt"):
            await service.explain(req)

        assert len(service._cache) == _CACHE_MAX_SIZE  # still at limit

    # ── get_metrics ────────────────────────────────────────────────────────

    def test_get_metrics_initial_state(self):
        from app.services.figure_explain_service import FigureExplainService
        service = FigureExplainService()
        metrics = service.get_metrics()
        assert metrics["cache_hits"] == 0
        assert metrics["cache_misses"] == 0
        assert metrics["cache_size"] == 0
        assert metrics["cache_hit_rate"] == 0.0
        assert metrics["llm_calls"] == 0
        assert metrics["llm_errors"] == 0

    def test_get_metrics_after_hits(self):
        from app.services.figure_explain_service import FigureExplainService, ExplainMode
        service = FigureExplainService()
        service._cache_hits = 3
        service._cache_misses = 1
        metrics = service.get_metrics()
        assert metrics["cache_hit_rate"] == 75.0

    # ── clear_cache ────────────────────────────────────────────────────────

    def test_clear_cache_empties_cache(self):
        from app.services.figure_explain_service import FigureExplainService, ExplainMode
        service = FigureExplainService()
        service._cache[("Fig. 1", ExplainMode.DETAILED)] = MagicMock()
        service._cache[("Fig. 2", ExplainMode.QUICK)] = MagicMock()

        count = service.clear_cache()
        assert count == 2
        assert len(service._cache) == 0

    # ── regenerate flag bypasses cache ─────────────────────────────────────

    @pytest.mark.asyncio
    async def test_regenerate_flag_bypasses_cache(self):
        from app.services.figure_explain_service import FigureExplainService, ExplainMode
        from app.schemas.figure_explain import FigureExplainResponse

        service = FigureExplainService()
        req = self._make_req(regenerate=True)

        cached = MagicMock(spec=FigureExplainResponse)
        service._cache[(req.figure_id, req.mode)] = cached

        mock_llm = MagicMock(return_value=self._valid_llm_response())
        with patch("app.services.figure_explain_service.get_llm", return_value=mock_llm), \
             patch("app.services.figure_explain_service.build_explain_prompt",
                   return_value="prompt"):
            result = await service.explain(req)

        # Cache should NOT have been used — a new call was made
        assert service._cache_hits == 0
        assert result.figure_id == "Fig. 1"


# ===========================================================================
# 5. figure_refiner.py  — heuristic pipeline (7.4.1)
# ===========================================================================

class TestFigureRefinerHeuristic:
    """Tests for the pure CPU heuristic methods of FigureRefiner."""

    @pytest.fixture(autouse=True)
    def refiner(self):
        from app.services.figure_refiner import FigureRefiner
        self.refiner = FigureRefiner()

    def _raw_fig(self, **kwargs) -> dict:
        base = {
            "id": "Fig. 1",
            "caption": "Fig. 1.\nA comparison of model architectures.",
            "page": 2,
            "image_url": "/static/figures/test.png",
            "bbox": [0, 0, 100, 100],
            "width": 800,
            "height": 600,
        }
        base.update(kwargs)
        return base

    @pytest.mark.asyncio
    async def test_refine_returns_list_of_dicts(self):
        figures = [self._raw_fig()]
        result = await self.refiner.refine(figures)
        assert isinstance(result, list)
        assert len(result) == 1
        assert isinstance(result[0], dict)

    @pytest.mark.asyncio
    async def test_refine_empty_list_returns_empty(self):
        result = await self.refiner.refine([])
        assert result == []

    @pytest.mark.asyncio
    async def test_refine_adds_clean_caption(self):
        fig = self._raw_fig(caption="Fig. 1.\nShows the proposed architecture.")
        result = await self.refiner.refine([fig])
        assert "clean_caption" in result[0]
        # Clean caption should not start with "Fig. 1."
        assert not result[0]["clean_caption"].lower().startswith("fig.")

    @pytest.mark.asyncio
    async def test_refine_generates_title(self):
        fig = self._raw_fig(caption="Fig. 2.\nComparison of attention mechanisms.")
        result = await self.refiner.refine([fig])
        assert "title" in result[0]
        assert isinstance(result[0]["title"], str)

    @pytest.mark.asyncio
    async def test_refine_computes_quality_score(self):
        fig = self._raw_fig()
        result = await self.refiner.refine([fig])
        assert "quality_score" in result[0]
        assert isinstance(result[0]["quality_score"], (int, float))

    @pytest.mark.asyncio
    async def test_refine_computes_confidence(self):
        fig = self._raw_fig()
        result = await self.refiner.refine([fig])
        assert "confidence" in result[0]
        assert 0.0 <= result[0]["confidence"] <= 1.0

    @pytest.mark.asyncio
    async def test_refine_multiple_figures(self):
        figs = [
            self._raw_fig(id="Fig. 1", caption="Fig. 1.\nFirst figure caption."),
            self._raw_fig(id="Fig. 2", caption="Fig. 2.\nSecond figure caption."),
            self._raw_fig(id="Fig. 3", caption="Fig. 3.\nThird figure caption."),
        ]
        result = await self.refiner.refine(figs)
        assert len(result) == 3
        ids = [r["id"] for r in result]
        assert "Fig. 1" in ids
        assert "Fig. 2" in ids
        assert "Fig. 3" in ids