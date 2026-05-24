"""
test_routes.py
==============
Integration-style route tests using FastAPI TestClient.
All external LLM, PDF, and vector-store dependencies are mocked so tests
run fast and deterministically.

Coverage targets
----------------
  chat_routes.py      — all branches (casual, no-paper, enrichment,
                         retrieval error, empty retrieval, LLM error, success,
                         clear-session)
  upload.py           — all validation branches + happy path
  explain_routes.py   — model fallback, empty LLM reply, LLM error, success
  figure_routes.py    — cache hit/miss/version-mismatch, missing PDF, disk-
                         missing, timeout, extraction error, empty figures,
                         large figure count, refinement error, size limit,
                         success, helper functions
  figure_explain.py   — success, service exception, metrics endpoint
  citation_graph.py   — no PDFs, no API results, full happy path
"""

import asyncio
import io
import os
import sys
from collections import deque
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# Mock heavy external dependencies BEFORE any app code is imported.
# ---------------------------------------------------------------------------
_EXTERNAL_MOCKS = [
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
    "requests",
]
for _mod in _EXTERNAL_MOCKS:
    if _mod not in sys.modules:
        sys.modules[_mod] = MagicMock()

# Keep real numpy — retriever.py uses it for real array math.
import numpy as np  # noqa: E402  (must come after sys.modules setup)

# Now import the FastAPI test machinery and app routes.
from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.routes import (  # noqa: E402
    chat_routes,
    citation_graph,
    explain_routes,
    figure_explain,
    figure_routes,
)
from app.routes.upload import router as upload_router  # noqa: E402
from app.routes.chat_routes import _sessions, _turn_counters  # noqa: E402


# ---------------------------------------------------------------------------
# Shared FastAPI app fixture
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def app():
    _app = FastAPI()
    _app.include_router(chat_routes.router)
    _app.include_router(upload_router)
    _app.include_router(explain_routes.router)
    _app.include_router(figure_routes.router)
    _app.include_router(figure_explain.router)
    _app.include_router(citation_graph.router)
    return _app


@pytest.fixture(scope="module")
def client(app):
    return TestClient(app)


# ---------------------------------------------------------------------------
# Helper: inject a ready-to-use session into _sessions
# ---------------------------------------------------------------------------
FAKE_SID = "test-session-00000000"
FAKE_PDF_PATH = "uploaded_papers/test.pdf"

_MOCK_FAISS_INDEX = MagicMock()
_MOCK_FAISS_INDEX.search = MagicMock(
    return_value=(
        np.array([[0.05, 0.1]]),
        np.array([[0, 1]]),
    )
)


def _make_session(with_paper: bool = True, pdf_exists: bool = True) -> dict:
    """Inject a synthetic session and return its ID."""
    sid = FAKE_SID
    chunks = ["Chunk one about transformers.", "Chunk two about attention."] if with_paper else None
    index = _MOCK_FAISS_INDEX if with_paper else None
    pdf_path = FAKE_PDF_PATH if with_paper else None

    _sessions[sid] = {
        "history": deque(maxlen=10),
        "chunks": chunks,
        "index": index,
        "pdf_path": pdf_path,
    }
    _turn_counters[sid] = 0
    return sid


# ===========================================================================
# CHAT ROUTES
# ===========================================================================

class TestChatRoutes:

    def setup_method(self):
        _make_session(with_paper=True)

    # ── 2. Casual short-circuit ────────────────────────────────────────────

    def test_casual_input_returns_200_with_zero_chunks(self, client):
        with patch("app.routes.chat_routes.is_casual", return_value=True), \
             patch("app.routes.chat_routes.get_casual_reply", return_value="You're welcome!"):
            resp = client.post("/chat", json={"question": "thanks", "session_id": FAKE_SID})
        assert resp.status_code == 200
        data = resp.json()
        assert data["chunks_used"] == 0
        assert data["answer"] == "You're welcome!"

    # ── 3. Guard: no paper uploaded → 400 ─────────────────────────────────

    def test_no_paper_uploaded_returns_400(self, client):
        sid = "no-paper-session"
        _sessions[sid] = {"history": deque(maxlen=10), "chunks": None, "index": None}
        _turn_counters[sid] = 0

        with patch("app.routes.chat_routes.is_casual", return_value=False):
            resp = client.post("/chat", json={"question": "What is the paper about?",
                                              "session_id": sid})
        assert resp.status_code == 400

    # ── 4. Query enrichment — each keyword branch ─────────────────────────

    @pytest.mark.parametrize("question,expected_prefix", [
        ("show me the result", "research paper results"),
        ("explain the method used", "research paper methodology"),
        ("what is the approach", "research paper methodology"),
        ("what are the contribution of this paper", "research paper contributions"),
        ("what is attention", "research concept explanation"),
        ("define BERT", "research concept explanation"),
        ("explain the architecture", "research concept explanation"),
        ("meaning of positional encoding", "research concept explanation"),
        ("tell me about the dataset", "research paper context"),
    ])
    def test_enrich_query_keywords(self, question, expected_prefix, client):
        """Verify query enrichment prepends the correct domain framing."""
        from app.routes.chat_routes import _enrich_query
        enriched = _enrich_query(question)
        assert enriched.lower().startswith(expected_prefix.lower())

    # ── 5. Retrieval exception → 500 ──────────────────────────────────────

    def test_retrieval_exception_returns_500(self, client):
        with patch("app.routes.chat_routes.is_casual", return_value=False), \
             patch("app.routes.chat_routes.retrieve_chunks", side_effect=RuntimeError("FAISS down")):
            resp = client.post("/chat", json={"question": "What is the result?",
                                              "session_id": FAKE_SID})
        assert resp.status_code == 500

    # ── 6. Empty retrieval → friendly fallback ─────────────────────────────

    def test_empty_retrieval_returns_fallback_message(self, client):
        with patch("app.routes.chat_routes.is_casual", return_value=False), \
             patch("app.routes.chat_routes.retrieve_chunks", return_value=[]):
            resp = client.post("/chat", json={"question": "What is the result?",
                                              "session_id": FAKE_SID})
        assert resp.status_code == 200
        data = resp.json()
        assert data["chunks_used"] == 0
        assert "couldn't find" in data["answer"].lower() or "relevant" in data["answer"].lower()

    # ── 7a. Unknown model falls back to groq ──────────────────────────────

    def test_unknown_model_falls_back_gracefully(self, client):
        mock_llm = MagicMock(return_value="Answer about paper results.")

        with patch("app.routes.chat_routes.is_casual", return_value=False), \
             patch("app.routes.chat_routes.retrieve_chunks", return_value=["Relevant chunk."]), \
             patch("app.routes.chat_routes.build_prompt", return_value="prompt"), \
             patch("app.routes.chat_routes.get_llm", side_effect=[ValueError("bad model"), mock_llm]):
            resp = client.post("/chat", json={"question": "What is the result?",
                                              "model": "groq",
                                              "session_id": FAKE_SID})
        assert resp.status_code == 200

    # ── 7b. LLM generation error → 500 ────────────────────────────────────

    def test_llm_generation_error_returns_500(self, client):
        mock_llm = MagicMock(side_effect=RuntimeError("LLM crashed"))
        with patch("app.routes.chat_routes.is_casual", return_value=False), \
             patch("app.routes.chat_routes.retrieve_chunks", return_value=["chunk"]), \
             patch("app.routes.chat_routes.build_prompt", return_value="prompt"), \
             patch("app.routes.chat_routes.get_llm", return_value=mock_llm):
            resp = client.post("/chat", json={"question": "What is the result?",
                                              "session_id": FAKE_SID})
        assert resp.status_code == 500

    # ── 8. Full happy path ─────────────────────────────────────────────────

    def test_successful_chat_returns_answer(self, client):
        mock_llm = MagicMock(return_value="The model achieves 94% accuracy.")
        with patch("app.routes.chat_routes.is_casual", return_value=False), \
             patch("app.routes.chat_routes.retrieve_chunks", return_value=["Relevant chunk about results."]), \
             patch("app.routes.chat_routes.build_prompt", return_value="built prompt"), \
             patch("app.routes.chat_routes.get_llm", return_value=mock_llm):
            resp = client.post("/chat", json={"question": "What are the results?",
                                              "session_id": FAKE_SID})
        assert resp.status_code == 200
        data = resp.json()
        assert data["answer"] == "The model achieves 94% accuracy."
        assert data["chunks_used"] == 1
        assert data["session_id"] == FAKE_SID

    # ── New session auto-created ──────────────────────────────────────────

    def test_omitting_session_id_creates_new_session(self, client):
        with patch("app.routes.chat_routes.is_casual", return_value=True), \
             patch("app.routes.chat_routes.get_casual_reply", return_value="Ok!"):
            resp = client.post("/chat", json={"question": "ok"})
        assert resp.status_code == 200
        assert resp.json()["session_id"] != ""

    # ── Clear session ──────────────────────────────────────────────────────

    def test_clear_session_not_found_returns_404(self, client):
        resp = client.delete("/chat/session/nonexistent-session-xyz")
        assert resp.status_code == 404

    def test_clear_session_success(self, client):
        resp = client.delete(f"/chat/session/{FAKE_SID}")
        assert resp.status_code == 200
        assert "cleared" in resp.json()["message"].lower()


# ===========================================================================
# UPLOAD ROUTES
# ===========================================================================

_VALID_PDF_HEADER = b"%PDF-1.4 " + b"A" * 500  # starts with %PDF magic bytes


class TestUploadRoutes:

    def _upload(self, client, content: bytes, content_type: str = "application/pdf",
                filename: str = "paper.pdf"):
        return client.post(
            "/api/v1/upload",
            files={"file": (filename, io.BytesIO(content), content_type)},
        )

    # ── Validation failures ────────────────────────────────────────────────

    def test_wrong_content_type_returns_415(self, client):
        resp = self._upload(client, b"not a pdf", content_type="text/plain")
        assert resp.status_code == 415

    def test_empty_file_returns_400(self, client):
        resp = self._upload(client, b"")
        assert resp.status_code == 400

    def test_non_pdf_magic_bytes_returns_400(self, client):
        resp = self._upload(client, b"PK\x03\x04" + b"x" * 500)  # ZIP header
        assert resp.status_code == 400

    def test_oversized_file_returns_413(self, client):
        big_content = b"%PDF-1.4 " + b"X" * (21 * 1024 * 1024)  # > 20 MB
        resp = self._upload(client, big_content)
        assert resp.status_code == 413

    # ── Pipeline failures ──────────────────────────────────────────────────

    def test_text_extraction_failure_returns_422(self, client):
        with patch("app.routes.upload.extract_text", side_effect=RuntimeError("corrupt PDF")), \
             patch("app.routes.upload.clear_old_pdfs"), \
             patch("app.routes.upload.clear_old_figures"), \
             patch("pathlib.Path.write_bytes"):
            resp = self._upload(client, _VALID_PDF_HEADER)
        assert resp.status_code == 422

    def test_no_extractable_text_returns_422(self, client):
        with patch("app.routes.upload.extract_text", return_value="   "), \
             patch("app.routes.upload.clear_old_pdfs"), \
             patch("app.routes.upload.clear_old_figures"), \
             patch("pathlib.Path.write_bytes"):
            resp = self._upload(client, _VALID_PDF_HEADER)
        assert resp.status_code == 422

    def test_chunking_failure_returns_500(self, client):
        with patch("app.routes.upload.extract_text", return_value="Sample paper text."), \
             patch("app.routes.upload.chunk_text", return_value=[]), \
             patch("app.routes.upload.clear_old_pdfs"), \
             patch("app.routes.upload.clear_old_figures"), \
             patch("pathlib.Path.write_bytes"):
            resp = self._upload(client, _VALID_PDF_HEADER)
        assert resp.status_code == 500

    def test_embedding_failure_returns_500(self, client):
        with patch("app.routes.upload.extract_text", return_value="Sample paper text."), \
             patch("app.routes.upload.chunk_text", return_value=["chunk1"]), \
             patch("app.routes.upload.create_vector_store", side_effect=RuntimeError("FAISS error")), \
             patch("app.routes.upload.clear_old_pdfs"), \
             patch("app.routes.upload.clear_old_figures"), \
             patch("pathlib.Path.write_bytes"):
            resp = self._upload(client, _VALID_PDF_HEADER)
        assert resp.status_code == 500

    # ── Happy path ────────────────────────────────────────────────────────

    def test_successful_upload_returns_201_with_metadata(self, client):
        mock_index = MagicMock()
        with patch("app.routes.upload.extract_text", return_value="Paper content about neural networks."), \
             patch("app.routes.upload.chunk_text", return_value=["chunk1", "chunk2"]), \
             patch("app.routes.upload.create_vector_store", return_value=(mock_index, None)), \
             patch("app.routes.upload.clear_old_pdfs"), \
             patch("app.routes.upload.clear_old_figures"), \
             patch("pathlib.Path.write_bytes"):
            resp = self._upload(client, _VALID_PDF_HEADER)
        assert resp.status_code == 201
        data = resp.json()
        assert data["chunks_created"] == 2
        assert "session_id" in data
        assert data["original_filename"] == "paper.pdf"

    # ── Utility functions ──────────────────────────────────────────────────

    def test_safe_filename_alphanumeric(self):
        from app.routes.upload import _safe_filename
        name = _safe_filename("my paper 2024!.pdf")
        assert name.endswith(".pdf")
        assert " " not in name
        assert "!" not in name

    def test_safe_filename_long_stem_capped(self):
        from app.routes.upload import _safe_filename
        long_name = "A" * 200 + ".pdf"
        result = _safe_filename(long_name)
        # stem is capped at 50 chars + UUID + ".pdf"
        parts = result.rsplit("_", 1)
        assert len(parts[0]) <= 50

    def test_clear_old_pdfs_deletes_files(self, tmp_path):
        from app.routes.upload import clear_old_pdfs, UPLOAD_DIR as REAL_UPLOAD_DIR
        import app.routes.upload as upload_mod
        # Create a dummy PDF file in a temp directory
        dummy = tmp_path / "test.pdf"
        dummy.write_bytes(b"%PDF-1.4")
        with patch("app.routes.upload.glob.glob", return_value=[str(dummy)]):
            clear_old_pdfs()
        assert not dummy.exists()

    def test_clear_old_figures_deletes_files(self, tmp_path):
        from app.routes.upload import clear_old_figures
        dummy_img = tmp_path / "fig1.png"
        dummy_img.write_bytes(b"PNG")
        with patch("app.routes.upload.glob.glob", return_value=[str(dummy_img)]):
            clear_old_figures()
        assert not dummy_img.exists()


# ===========================================================================
# EXPLAIN ROUTES
# ===========================================================================

class TestExplainRoutes:

    # ── Model fallback ────────────────────────────────────────────────────

    def test_unknown_model_falls_back_to_groq(self, client):
        mock_llm = MagicMock(return_value="Simple explanation of the text.")
        with patch("app.routes.explain_routes.get_llm",
                   side_effect=[ValueError("unknown"), mock_llm]), \
             patch("app.routes.explain_routes.build_explain_prompt", return_value="prompt"):
            resp = client.post("/explain-selection",
                               json={"selected_text": "Attention mechanisms weight input tokens."})
        assert resp.status_code == 200

    # ── Empty LLM reply ───────────────────────────────────────────────────

    def test_empty_llm_reply_replaced_with_placeholder(self, client):
        mock_llm = MagicMock(return_value="   ")
        with patch("app.routes.explain_routes.get_llm", return_value=mock_llm), \
             patch("app.routes.explain_routes.build_explain_prompt", return_value="prompt"):
            resp = client.post("/explain-selection",
                               json={"selected_text": "Some selected text passage."})
        assert resp.status_code == 200
        assert "empty" in resp.json()["answer"].lower()

    # ── LLM exception → 500 ───────────────────────────────────────────────

    def test_llm_exception_returns_500(self, client):
        mock_llm = MagicMock(side_effect=RuntimeError("provider down"))
        with patch("app.routes.explain_routes.get_llm", return_value=mock_llm), \
             patch("app.routes.explain_routes.build_explain_prompt", return_value="prompt"):
            resp = client.post("/explain-selection",
                               json={"selected_text": "Some selected text passage."})
        assert resp.status_code == 500

    # ── Success ───────────────────────────────────────────────────────────

    def test_successful_explain_returns_answer(self, client):
        mock_llm = MagicMock(return_value="Attention allows the model to focus on relevant tokens.")
        with patch("app.routes.explain_routes.get_llm", return_value=mock_llm), \
             patch("app.routes.explain_routes.build_explain_prompt", return_value="prompt"):
            resp = client.post("/explain-selection",
                               json={"selected_text": "Scaled dot-product attention."})
        assert resp.status_code == 200
        data = resp.json()
        assert "answer" in data
        assert data["source_chunks"] == []
        assert data["confidence"] == 0.0


# ===========================================================================
# FIGURE ROUTES — helper functions (pure, no HTTP needed)
# ===========================================================================

class TestFigureRouteHelpers:

    def test_path_to_url_empty_string(self):
        from app.routes.figure_routes import _path_to_url
        assert _path_to_url("") == ""

    def test_path_to_url_already_absolute(self):
        from app.routes.figure_routes import _path_to_url
        assert _path_to_url("/static/papers/abc.pdf") == "/static/papers/abc.pdf"

    def test_path_to_url_relative_gets_prefixed(self):
        from app.routes.figure_routes import _path_to_url
        assert _path_to_url("static/papers/abc.pdf") == "/static/papers/abc.pdf"

    def test_extract_figure_number_with_integer(self):
        from app.routes.figure_routes import _extract_figure_number
        assert _extract_figure_number("Fig. 10") == 10

    def test_extract_figure_number_word_figure(self):
        from app.routes.figure_routes import _extract_figure_number
        assert _extract_figure_number("Figure 2") == 2

    def test_extract_figure_number_no_number(self):
        from app.routes.figure_routes import _extract_figure_number
        assert _extract_figure_number("unknown") == 0

    def test_extract_figure_number_empty_string(self):
        from app.routes.figure_routes import _extract_figure_number
        assert _extract_figure_number("") == 0

    def test_build_response_without_timing_metadata(self):
        from app.routes.figure_routes import _build_response
        resp = _build_response("sid-1", [], pdf_url="/static/test.pdf")
        body = resp.body
        import json
        data = json.loads(body)
        assert data["total_figures"] == 0
        assert data["session_id"] == "sid-1"
        assert "metadata" not in data

    def test_build_response_with_timing_metadata(self):
        from app.routes.figure_routes import _build_response
        import json
        resp = _build_response("sid-2", [], pdf_url="/static/t.pdf",
                               extraction_time=1.5, refinement_time=0.5, total_time=2.0)
        data = json.loads(resp.body)
        assert "metadata" in data
        assert data["metadata"]["extraction_time"] == 1.5
        assert data["metadata"]["refinement_time"] == 0.5
        assert data["metadata"]["total_time"] == 2.0


# ===========================================================================
# FIGURE ROUTES — HTTP endpoint
# ===========================================================================

class TestFigureRoutesEndpoint:

    def setup_method(self):
        _make_session(with_paper=True)

    def _sid_without_pdf(self) -> str:
        sid = "no-pdf-session"
        _sessions[sid] = {"history": deque(maxlen=10), "chunks": None,
                          "index": None, "pdf_path": None}
        return sid

    # ── 404 — no PDF in session ───────────────────────────────────────────

    def test_no_pdf_in_session_returns_404(self, client):
        sid = self._sid_without_pdf()
        resp = client.get("/api/v1/figures", params={"session_id": sid})
        assert resp.status_code == 404

    # ── Cache hit ──────────────────────────────────────────────────────────

    def test_cache_hit_returns_cached_figures(self, client):
        cached_fig = {"id": "Fig. 1", "title": "Architecture", "page": 1}
        _sessions[FAKE_SID]["figures"] = [cached_fig]
        _sessions[FAKE_SID]["figures_version"] = "7.4.1"

        resp = client.get("/api/v1/figures", params={"session_id": FAKE_SID})
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_figures"] == 1
        assert data["figures"][0]["id"] == "Fig. 1"

        # Cleanup
        del _sessions[FAKE_SID]["figures"]
        del _sessions[FAKE_SID]["figures_version"]

    # ── Cache version mismatch → invalidated ──────────────────────────────

    def test_cache_version_mismatch_triggers_re_extraction(self, client):
        _sessions[FAKE_SID]["figures"] = [{"id": "Fig. OLD"}]
        _sessions[FAKE_SID]["figures_version"] = "0.0.0"  # stale

        with patch("app.routes.figure_routes.extract_figures", return_value=[]), \
             patch("pathlib.Path.exists", return_value=True):
            resp = client.get("/api/v1/figures", params={"session_id": FAKE_SID})
        assert resp.status_code == 200

        if "figures" in _sessions[FAKE_SID]:
            del _sessions[FAKE_SID]["figures"]
        if "figures_version" in _sessions[FAKE_SID]:
            del _sessions[FAKE_SID]["figures_version"]

    # ── 422 — PDF missing on disk ──────────────────────────────────────────

    def test_pdf_missing_on_disk_returns_422(self, client):
        with patch("pathlib.Path.exists", return_value=False):
            resp = client.get("/api/v1/figures", params={"session_id": FAKE_SID})
        assert resp.status_code == 422

    # ── 504 — extraction timeout ──────────────────────────────────────────

    def test_extraction_timeout_returns_504(self, client):
        with patch("pathlib.Path.exists", return_value=True), \
             patch("app.routes.figure_routes.asyncio.wait_for",
                   AsyncMock(side_effect=asyncio.TimeoutError)):
            resp = client.get("/api/v1/figures", params={"session_id": FAKE_SID})
        assert resp.status_code == 504

    # ── 500 — extraction exception ────────────────────────────────────────

    def test_extraction_exception_returns_500(self, client):
        with patch("pathlib.Path.exists", return_value=True), \
             patch("app.routes.figure_routes.asyncio.wait_for",
                   AsyncMock(side_effect=RuntimeError("fitz crashed"))):
            resp = client.get("/api/v1/figures", params={"session_id": FAKE_SID})
        assert resp.status_code == 500

    # ── No figures extracted ──────────────────────────────────────────────

    def test_no_figures_extracted_returns_empty_list(self, client):
        with patch("pathlib.Path.exists", return_value=True), \
             patch("app.routes.figure_routes.asyncio.wait_for",
                   AsyncMock(return_value=[])):
            resp = client.get("/api/v1/figures", params={"session_id": FAKE_SID})
        assert resp.status_code == 200
        assert resp.json()["total_figures"] == 0

    # ── Refinement exception → 500 ────────────────────────────────────────

    def test_refinement_exception_returns_500(self, client):
        raw = [{"id": "Fig. 1", "caption": "Fig. 1. Result chart.", "page": 1}]
        with patch("pathlib.Path.exists", return_value=True), \
             patch("app.routes.figure_routes.asyncio.wait_for", AsyncMock(return_value=raw)), \
             patch("app.routes.figure_routes._refiner.refine_and_enrich",
                   AsyncMock(side_effect=RuntimeError("LLM error"))):
            resp = client.get("/api/v1/figures", params={"session_id": FAKE_SID})
        assert resp.status_code == 500

    # ── Response size guard ───────────────────────────────────────────────

    def test_response_size_limited_to_100_figures(self, client):
        raw = [{"id": f"Fig. {i}", "page": 1} for i in range(120)]
        refined = [{"id": f"Fig. {i}", "page": 1} for i in range(120)]
        with patch("pathlib.Path.exists", return_value=True), \
             patch("app.routes.figure_routes.asyncio.wait_for", AsyncMock(return_value=raw)), \
             patch("app.routes.figure_routes._refiner.refine_and_enrich",
                   AsyncMock(return_value=refined)):
            resp = client.get("/api/v1/figures", params={"session_id": FAKE_SID})
        assert resp.status_code == 200
        assert resp.json()["total_figures"] == 100

    # ── Happy path ────────────────────────────────────────────────────────

    def test_successful_figure_extraction(self, client):
        raw = [{"id": "Fig. 1", "caption": "Fig. 1. Architecture diagram.", "page": 2}]
        refined = [{"id": "Fig. 1", "title": "Architecture", "page": 2, "type": "diagram"}]
        with patch("pathlib.Path.exists", return_value=True), \
             patch("app.routes.figure_routes.asyncio.wait_for", AsyncMock(return_value=raw)), \
             patch("app.routes.figure_routes._refiner.refine_and_enrich",
                   AsyncMock(return_value=refined)):
            resp = client.get("/api/v1/figures", params={"session_id": FAKE_SID})
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_figures"] == 1
        assert data["figures"][0]["title"] == "Architecture"


# ===========================================================================
# FIGURE EXPLAIN ROUTES
# ===========================================================================

class TestFigureExplainRoutes:

    _REQ_BODY = {
        "figure_id": "Fig. 3",
        "title": "TUDA Architecture",
        "description": "Block diagram showing encoder-decoder with cross-attention layers.",
        "caption": "Fig. 3. Illustration of the TUDA architecture used in this work.",
        "type": "diagram",
        "page": 4,
        "mode": "detailed",
    }

    def test_explain_figure_success(self, client):
        from app.schemas.figure_explain import FigureExplainResponse, ExplainMode
        mock_response = MagicMock(spec=FigureExplainResponse)
        mock_response.model_dump.return_value = {
            "figure_id": "Fig. 3",
            "mode": "detailed",
            "summary": "Cross-attention enables domain adaptation.",
            "insights": ["Insight one.", "Insight two.", "Insight three."],
            "simple_explanation": "Like translating between two languages.",
            "key_takeaway": "Per-block cross-attention reduces domain gap by 12%.",
            "cached": False,
        }
        with patch("app.routes.figure_explain.explain_service.explain",
                   AsyncMock(return_value=mock_response)):
            resp = client.post("/api/v1/figure/explain", json=self._REQ_BODY)
        assert resp.status_code == 200
        data = resp.json()
        assert data["figure_id"] == "Fig. 3"
        assert "summary" in data

    def test_explain_figure_service_exception_returns_500(self, client):
        with patch("app.routes.figure_explain.explain_service.explain",
                   AsyncMock(side_effect=RuntimeError("unexpected"))):
            resp = client.post("/api/v1/figure/explain", json=self._REQ_BODY)
        assert resp.status_code == 500

    def test_get_explain_metrics_returns_200(self, client):
        with patch("app.routes.figure_explain.explain_service.get_metrics",
                   return_value={"cache_hits": 0, "cache_misses": 1, "llm_calls": 1}):
            resp = client.get("/api/v1/figure/explain/metrics")
        assert resp.status_code == 200
        data = resp.json()
        assert "cache_hits" in data


# ===========================================================================
# CITATION GRAPH
# ===========================================================================

class TestCitationGraph:

    def test_no_pdfs_returns_empty_nodes_and_edges(self, client):
        with patch("os.listdir", return_value=[]):
            resp = client.get("/citation-graph", params={"session_id": FAKE_SID})
        assert resp.status_code == 200
        data = resp.json()
        assert data["nodes"] == []
        assert data["edges"] == []

    def test_no_openalex_results_returns_empty(self, client):
        mock_doc = MagicMock()
        mock_page = MagicMock()
        mock_page.get_text.return_value = "Attention Is All You Need\nVaswani et al. 2017"
        mock_doc.__getitem__ = MagicMock(return_value=mock_page)

        fitz_mod = sys.modules["fitz"]
        fitz_mod.open = MagicMock(return_value=mock_doc)

        mock_req = sys.modules["requests"]
        mock_req.get.return_value = MagicMock(
            json=MagicMock(return_value={"results": []})
        )

        with patch("os.listdir", return_value=["paper.pdf"]), \
             patch("os.path.getctime", return_value=1000.0), \
             patch("os.path.join", return_value="uploaded_papers/paper.pdf"):
            resp = client.get("/citation-graph", params={"session_id": FAKE_SID})
        assert resp.status_code == 200
        data = resp.json()
        assert data["nodes"] == []
        assert data["edges"] == []

    def test_successful_citation_graph_with_references(self, client):
        """Verify node/edge schema is returned when OpenAlex finds a paper."""
        main_paper = {
            "id": "https://openalex.org/W123",
            "title": "Attention Is All You Need",
            "publication_year": 2017,
            "cited_by_count": 5000,
            "referenced_works": ["https://openalex.org/W456"],
        }
        ref_paper = {
            "id": "https://openalex.org/W456",
            "title": "BERT: Pre-training of Deep Bidirectional Transformers",
            "publication_year": 2019,
            "cited_by_count": 3000,
            "referenced_works": [],
        }

        mock_doc = MagicMock()
        mock_page = MagicMock()
        mock_page.get_text.return_value = "Attention Is All You Need\n"
        mock_doc.__getitem__ = MagicMock(return_value=mock_page)

        fitz_mod = sys.modules["fitz"]
        fitz_mod.open = MagicMock(return_value=mock_doc)

        search_response = MagicMock()
        search_response.json.return_value = {"results": [main_paper]}
        search_response.status_code = 200

        ref_response = MagicMock()
        ref_response.json.return_value = ref_paper
        ref_response.status_code = 200

        requests_mod = sys.modules["requests"]
        requests_mod.get.side_effect = [search_response, ref_response]

        with patch("os.listdir", return_value=["paper.pdf"]), \
             patch("os.path.getctime", return_value=1000.0), \
             patch("os.path.join", return_value="uploaded_papers/paper.pdf"):
            resp = client.get("/citation-graph", params={"session_id": FAKE_SID})

        assert resp.status_code == 200
        data = resp.json()
        assert len(data["nodes"]) >= 1
        assert data["nodes"][0]["id"] == "https://openalex.org/W123"