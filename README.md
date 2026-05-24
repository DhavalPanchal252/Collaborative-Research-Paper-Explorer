<p align="center">
  <!-- <img src="images/logo.jpeg" alt="ArxivMind Logo" width="200"> -->
  <h1 align="center">ArxivMind</h1>
  <p align="center">
    <strong>AI-Powered Research Paper Analysis Platform</strong>
  </p>
  <p align="center">
    Upload academic PDFs • Chat with your paper using RAG • Explore extracted figures with AI explanations
  </p>
</p>

---

## � Demo

Watch ArxivMind in action:

[![ArxivMind Demo](https://img.youtube.com/vi/1rjdQ2PEF0I/maxresdefault.jpg)](https://youtu.be/1rjdQ2PEF0I?si=RhPIrAfVX8Wq6SGk)

**[🎬 Watch Full Demo on YouTube](https://youtu.be/1rjdQ2PEF0I?si=RhPIrAfVX8Wq6SGk)**

---

## �📌 About

**ArxivMind** is a full-stack, AI-powered platform that transforms the way researchers interact with academic papers. Upload any research PDF — the system automatically extracts text, builds a semantic search index, discovers figures, and lets you have a natural-language conversation grounded in the paper's content using **Retrieval-Augmented Generation (RAG)**.

Built with **FastAPI**, **React 19**, **FAISS**, and multi-provider LLM integration (Groq, Gemini, Ollama), ArxivMind delivers sub-2-second responses and a premium research experience.

---

## ✨ Features

### 📄 PDF Upload & Session Management
- Drag-and-drop or browse PDF upload with automatic processing
- UUID-based session management with browser `localStorage` persistence
- Automatic text extraction, chunking, and FAISS vector indexing
- Session resilience across page refreshes

### 💬 Conversational AI Chat (RAG Pipeline)
- **Retrieval-Augmented Generation** — answers are grounded in the paper's content
- **Multi-LLM Support** with seamless switching:
  | Provider | Use Case | Latency |
  |----------|----------|---------|
  | **Groq** (Llama-3) | Primary — fast inference | ~2s |
  | **Gemini** | Fallback provider | ~3s |
  | **Ollama** | Local / private deployments | Variable |
- Intelligent **query enrichment** for domain-specific retrieval
- **Follow-up question detection** with conversation context injection
- **Casual query short-circuiting** (greetings, small-talk handled instantly)
- Source chunk provenance — see exactly which sections informed the answer

### 🔍 Text Selection Explanation
- Select any text in the PDF viewer → get an instant AI-powered explanation
- Stateless design — works independently of the session for scalability
- Confidence scoring on every response

### 🖼️ Advanced Figure Extraction & AI Explanation
- **Intelligent extraction** — region-based rendering with layout-aware detection (handles multi-column papers)
- **Multi-version refinement pipeline** (v1–v4) with quality scoring (0–5 scale)
- **Type classification**: Graph, Diagram, Table, Chart, Image
- **Caption extraction** with heuristic confidence scoring and deduplication
- **AI-Powered Figure Explanations** in multiple modes:
  | Mode | Description |
  |------|-------------|
  | 🚀 Quick | 10-second scan with key takeaway |
  | 📖 Detailed | Comprehensive analysis with methodology |
  | 🎓 Simple | ELI5-style explanation for accessibility |
  | 🔬 Methodology | Research approach explanation |
- **LRU caching** (512-entry) for frequently explained figures
- Premium gallery UI with search, multi-criteria filtering, and keyboard navigation

### 📊 Citation Graph (Foundation)
- Navigation tab integrated in header
- Infrastructure for interactive academic citation network visualization
- Designed for D3.js / Cytoscape.js integration

### 🎨 UI/UX
- **Dark / Light mode** with system preference detection and `localStorage` persistence
- 50+ theme-aware component states via CSS custom properties
- Responsive design for all screen sizes
- Smooth animations, skeleton loading states, and lazy-loaded components
- PDF viewer with annotation layer, page navigation, sections panel, and notes panel

---

## 🛠️ Tech Stack

### Backend

| Technology | Purpose |
|------------|---------|
| [FastAPI](https://fastapi.tiangolo.com/) | Async REST API framework |
| [FAISS](https://github.com/facebookresearch/faiss) | Semantic vector similarity search |
| [Sentence-Transformers](https://www.sbert.net/) (`all-MiniLM-L6-v2`) | 384-dim embedding generation |
| [PyPDF2](https://pypdf2.readthedocs.io/) / [pdf2image](https://github.com/Belval/pdf2image) | PDF parsing & image rendering |
| [Groq SDK](https://console.groq.com/) | Primary LLM provider (Llama-3) |
| [Google Generative AI](https://ai.google.dev/) | Fallback LLM provider (Gemini) |
| [Ollama](https://ollama.com/) | Local LLM option |
| [Uvicorn](https://www.uvicorn.org/) | ASGI server |
| [Pydantic](https://docs.pydantic.dev/) | Request/response validation |
| [Pytest](https://pytest.org/) | Unit & integration testing |

### Frontend

| Technology | Purpose |
|------------|---------|
| [React 19](https://react.dev/) | UI library |
| [Vite 8](https://vitejs.dev/) | Build tool & dev server |
| [react-pdf](https://github.com/wojtekmaj/react-pdf) | PDF rendering with annotation layer |
| [react-force-graph-2d](https://github.com/vasturiano/react-force-graph) | Citation network visualization |
| [pdf-lib](https://pdf-lib.js.org/) | Client-side PDF utilities |
| Vanilla CSS (4,200+ lines) | Full theme system with dark/light mode |

---

## 🏗️ Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React + Vite)                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────────┐  │
│  │PDF Viewer│  │Chat Panel│  │  Figure   │  │  Citation  │  │
│  │          │  │          │  │  Gallery  │  │   Graph    │  │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └─────┬──────┘  │
│       │              │             │               │         │
└───────┼──────────────┼─────────────┼───────────────┼─────────┘
        │              │             │               │
    HTTP/REST      HTTP/REST     HTTP/REST       HTTP/REST
        │              │             │               │
┌───────┼──────────────┼─────────────┼───────────────┼─────────┐
│       ▼              ▼             ▼               ▼         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────────┐   │
│  │  Upload  │  │   Chat   │  │  Figure  │  │  Citation  │   │
│  │  Route   │  │  Route   │  │  Routes  │  │   Route    │   │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────────────┘   │
│       │              │             │                          │
│       ▼              ▼             ▼                          │
│  ┌──────────────────────────────────────────┐                │
│  │           Core Processing Layer          │                │
│  │  ┌─────────┐ ┌──────────┐ ┌───────────┐ │                │
│  │  │RAG Pipe-│ │Figure    │ │Figure     │ │                │
│  │  │line     │ │Extractor │ │Explainer  │ │                │
│  │  └────┬────┘ └─────┬────┘ └─────┬─────┘ │                │
│  └───────┼────────────┼────────────┼────────┘                │
│          ▼            ▼            ▼                          │
│  ┌──────────────────────────────────────────┐                │
│  │           Data & Storage Layer           │                │
│  │  ┌────────┐ ┌─────┐ ┌─────┐ ┌────────┐  │                │
│  │  │Session │ │FAISS│ │ LRU │ │  File  │  │                │
│  │  │Store   │ │Index│ │Cache│ │Storage │  │                │
│  │  └────────┘ └─────┘ └─────┘ └────────┘  │                │
│  └──────────────────────────────────────────┘                │
│                 Backend (FastAPI)                             │
└──────────────────────────┬───────────────────────────────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
         ┌────────┐  ┌────────┐  ┌──────────┐
         │  Groq  │  │ Gemini │  │  Ollama  │
         │ (LLM)  │  │ (LLM)  │  │ (Local)  │
         └────────┘  └────────┘  └──────────┘
```

### Key Architectural Patterns

| Pattern | Implementation | Purpose |
|---------|---------------|---------|
| **RAG** | Query → FAISS Search → LLM Context Build → LLM Call | Factual, paper-grounded responses |
| **Multi-Provider Failover** | Groq (20s timeout) → Gemini fallback | High availability |
| **Session-Based** | UUID stored in `localStorage` | Multi-document analysis |
| **LRU Caching** | 512-entry `OrderedDict` keyed on `(figure_id, mode)` | Fast figure explanation retrieval |
| **Stateless Explain** | `/explain-selection` endpoint — no session needed | Independent scalability |
| **Component-Based UI** | React lazy loading + Suspense boundaries | Reduced initial bundle size |

### RAG Pipeline Flow

```
User Question
      │
      ▼
┌─────────────┐    ┌──────────────┐    ┌──────────────┐
│   Casual?   │───▶│  Quick Reply  │───▶│   Response   │
│  Detection  │ Y  │              │    │              │
└──────┬──────┘    └──────────────┘    └──────────────┘
       │ N
       ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│    Query     │───▶│   Sentence   │───▶│    FAISS     │
│  Enrichment  │    │  Transformer │    │  Top-5 Search│
└──────────────┘    │  Embedding   │    └──────┬───────┘
                    └──────────────┘           │
                                              ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   Response   │◀───│  LLM Call    │◀───│ Build Prompt │
│   + Store    │    │ (Groq/Gemini)│    │ (Chunks +    │
│   History    │    │              │    │  History)    │
└──────────────┘    └──────────────┘    └──────────────┘
```

---

## 📂 Project Structure

```
ArxivMind/
├── backend/                          # FastAPI microservice
│   ├── app/
│   │   ├── main.py                   # Application entry point & route registration
│   │   ├── routes/
│   │   │   ├── upload.py             # PDF upload & session creation
│   │   │   ├── chat_routes.py        # RAG-based chat endpoint
│   │   │   ├── explain_routes.py     # Stateless text explanation
│   │   │   ├── figure_routes.py      # Figure extraction & gallery API
│   │   │   ├── figure_explain.py     # AI figure explanation endpoint
│   │   │   └── citation_graph.py     # Citation network API
│   │   ├── services/
│   │   │   ├── pdf_parser.py         # PDF text extraction
│   │   │   ├── retriever.py          # FAISS semantic search & RAG retrieval
│   │   │   ├── embedding.py          # Sentence-Transformer embedding service
│   │   │   ├── figure_extractor.py   # Region-based figure extraction
│   │   │   ├── figure_refiner.py     # Quality scoring & type classification
│   │   │   ├── figure_explain_service.py  # Multi-mode AI explanation
│   │   │   ├── store.py              # In-memory session store
│   │   │   └── llm/                  # LLM provider abstraction
│   │   │       ├── factory.py        # Provider factory pattern
│   │   │       ├── groq_llm.py       # Groq (Llama-3) integration
│   │   │       ├── gemini_llm.py     # Google Gemini integration
│   │   │       ├── ollama_llm.py     # Ollama local LLM
│   │   │       └── llm_utils.py      # Intent detection, casual queries, prompts
│   │   ├── schemas/                  # Pydantic request/response models
│   │   └── utils/                    # Shared utilities
│   ├── tests/
│   │   ├── test_routes.py            # API endpoint tests
│   │   ├── test_services.py          # Service layer tests
│   │   ├── test_chunker.py           # Text chunking tests
│   │   ├── test_llm_utils.py         # LLM utility tests
│   │   └── test_mutation.py          # Mutation testing
│   ├── requirements.txt              # Python dependencies
│   └── .env                          # API keys (not committed)
│
├── frontend/                         # React 19 + Vite SPA
│   ├── src/
│   │   ├── App.jsx                   # Root component & routing
│   │   ├── main.jsx                  # Application entry point
│   │   ├── index.css                 # Theme system (4,200+ lines)
│   │   ├── components/
│   │   │   ├── PDFViewer.jsx         # PDF rendering with annotation layer
│   │   │   ├── ChatPanel.jsx         # Chat interface
│   │   │   ├── ChatMessage.jsx       # Individual message component
│   │   │   ├── FigureExplorer.jsx    # Figure gallery view
│   │   │   ├── UploadPanel.jsx       # Drag-and-drop upload
│   │   │   ├── ModelSelector.jsx     # LLM provider selector
│   │   │   ├── EmptyState.jsx        # Welcome/empty state UI
│   │   │   ├── PDFToolbar.jsx        # PDF navigation controls
│   │   │   ├── AnnotationLayer.jsx   # PDF text highlighting
│   │   │   ├── figure/
│   │   │   │   ├── FigureCard.jsx    # Figure thumbnail card
│   │   │   │   ├── FigureModal.jsx   # Full figure view modal
│   │   │   │   ├── FigureExplainPanel.jsx  # AI explanation panel
│   │   │   │   ├── FigureToolbar.jsx # Figure search & filter controls
│   │   │   │   └── FigureSkeleton.jsx # Loading skeleton
│   │   │   ├── layout/
│   │   │   │   └── Header.jsx        # App header with navigation
│   │   │   └── sidebar/
│   │   │       ├── NotesPanel.jsx    # User notes
│   │   │       ├── SectionsPanel.jsx # Document sections
│   │   │       └── PaperInfo.jsx     # Paper metadata
│   │   ├── api/
│   │   │   ├── upload.js             # Upload API client
│   │   │   ├── chat.js               # Chat API client
│   │   │   └── explain.js            # Explain API client
│   │   ├── services/                 # Frontend service layer
│   │   └── utils/                    # Shared utilities
│   ├── package.json
│   └── vite.config.js
│
├── demo/                             # Standalone HTML demo
│   └── research-explorer.html
│
└── docs/                             # (Documentation files at root)
    ├── SYSTEM_DESIGN.md              # Full system design document
    ├── DESIGN_DOCUMENT.md            # Class, sequence, state diagrams
    ├── REQUIREMENTS_AND_USE_CASES.md # Requirements specification
    ├── SPRINT_DETAILS.md             # Sprint-by-sprint breakdown
    ├── TESTING_REPORT.md             # Testing results
    ├── UNIT_TESTING.md               # Unit test documentation
    ├── SYSTEM_TESTING.md             # System test documentation
    ├── MUTATION_TESTING.md           # Mutation testing report
    ├── GUI_TESTING.md                # GUI test documentation
    └── NON_FUNCTIONAL_TESTING.md     # Performance & load testing
```

---

## 🚀 Getting Started

### Prerequisites

- **Python** 3.10+
- **Node.js** 18+
- **npm** 9+
- API keys for at least one LLM provider (Groq recommended)

### 1. Clone the Repository

```bash
git clone https://github.com/DhavalPanchal252/Collaborative-Research-Paper-Explorer.git
cd Collaborative-Research-Paper-Explorer
```

### 2. Backend Setup

```bash
# Navigate to backend
cd backend

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
# Create a .env file in the backend/ directory:
```

Create `backend/.env`:
```env
GROQ_API_KEY=your_groq_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
```

```bash
# Start the backend server
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`. Verify with:
```
GET http://localhost:8000/     →  {"message": "API running 🚀"}
```

### 3. Frontend Setup

```bash
# Open a new terminal and navigate to frontend
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The app will be available at `http://localhost:5173`.

### 4. (Optional) Ollama Setup for Local LLM

```bash
# Install Ollama: https://ollama.com/
ollama pull llama3
ollama serve
```

---

## 📡 API Reference

### Base URL: `http://localhost:8000`

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/api/v1/upload` | Upload PDF and create session |
| `POST` | `/api/v1/chat` | Ask question about paper (RAG) |
| `POST` | `/api/v1/explain-selection` | Explain selected text (stateless) |
| `GET` | `/api/v1/figures/{session_id}` | Get extracted figures |
| `POST` | `/api/v1/figures/{session_id}/{figure_id}/explain` | AI explanation for a figure |
| `GET` | `/api/v1/citations/{session_id}` | Get citation graph data |

### Example: Upload a PDF

```bash
curl -X POST http://localhost:8000/api/v1/upload \
  -F "file=@research_paper.pdf"
```

**Response:**
```json
{
  "filename": "research_paper.pdf",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "chunks_created": 150,
  "file_size_bytes": 5242880
}
```

### Example: Ask a Question

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "question": "What are the main findings of this paper?",
    "model": "groq"
  }'
```

**Response:**
```json
{
  "answer": "The paper demonstrates that...",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "chunks_used": 5
}
```

### Example: Explain a Figure

```bash
curl -X POST http://localhost:8000/api/v1/figures/{session_id}/{figure_id}/explain \
  -H "Content-Type: application/json" \
  -d '{"mode": "detailed"}'
```

---

## 🧪 Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=term-missing

# Run specific test suites
pytest tests/test_routes.py -v        # API endpoint tests
pytest tests/test_services.py -v      # Service layer tests
pytest tests/test_chunker.py -v       # Text chunking tests
pytest tests/test_llm_utils.py -v     # LLM utility tests
pytest tests/test_mutation.py -v      # Mutation tests
```

### Test Coverage Summary

| Test Suite | Focus Area | Files |
|------------|------------|-------|
| `test_routes.py` | API endpoints (upload, chat, explain, figures) | 36 KB |
| `test_services.py` | Service layer (RAG, extraction, explanation) | 31 KB |
| `test_chunker.py` | Text chunking strategies | 12 KB |
| `test_llm_utils.py` | LLM utilities (intent, casual detection) | 5 KB |
| `test_mutation.py` | Mutation testing for code robustness | 7 KB |

### Testing Documentation

Detailed testing reports are available:
- [`TESTING_REPORT.md`](./TESTING_REPORT.md) — Comprehensive testing results
- [`UNIT_TESTING.md`](./UNIT_TESTING.md) — Unit test cases & results
- [`UNIT_TEST_CASES.md`](./UNIT_TEST_CASES.md) — Detailed test case specifications
- [`SYSTEM_TESTING.md`](./SYSTEM_TESTING.md) — End-to-end system tests
- [`GUI_TESTING.md`](./GUI_TESTING.md) — GUI testing documentation
- [`MUTATION_TESTING.md`](./MUTATION_TESTING.md) — Mutation testing analysis
- [`NON_FUNCTIONAL_TESTING.md`](./NON_FUNCTIONAL_TESTING.md) — Performance & load tests

---

## ⚙️ Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | ✅ (primary) | Groq API key for Llama-3 inference |
| `GEMINI_API_KEY` | Recommended | Google Gemini API key (fallback) |
| `OLLAMA_HOST` | Optional | Ollama server URL (default: `http://localhost:11434`) |

### Key Configuration Constants

| Setting | Value | Location |
|---------|-------|----------|
| Embedding model | `all-MiniLM-L6-v2` (384-dim) | `embedding.py` |
| FAISS top-K | 5 chunks | `retriever.py` |
| Chat history limit | 10 messages | `store.py` |
| LLM timeout | 20–25 seconds | `groq_llm.py` |
| Figure cache size | 512 entries (LRU) | `figure_explain_service.py` |
| Max PDF size | 50 MB | `upload.py` |

---

## 📈 Development Sprints

The project was developed over **6 Agile sprints** spanning **31 days** (March 27 – April 26, 2026):

| Sprint | Duration | Focus | Status |
|--------|----------|-------|--------|
| **Sprint 1** | Mar 27 – Apr 2 | PDF Upload & Session Management | ✅ Complete |
| **Sprint 2** | Apr 3 – Apr 15 | Conversational Chat System (RAG) | ✅ Complete |
| **Sprint 3** | Apr 8 – Apr 12 | Text Selection Explanation | ✅ Complete |
| **Sprint 4** | Apr 13 – Apr 22 | Figure Extraction & Management | ✅ Complete |
| **Sprint 5** | Apr 16 – Apr 24 | AI-Powered Figure Explanation | ✅ Complete |
| **Sprint 6** | Apr 23 – Apr 26 | Frontend Optimization & Deployment | ✅ Complete |

Full sprint breakdowns with user stories, task estimations, sequence diagrams, and acceptance criteria are documented in [`SPRINT_DETAILS.md`](./SPRINT_DETAILS.md).

---

## 🔮 Future Enhancements

- [ ] **Citation Graph Visualization** — Interactive network graph showing paper-to-paper citations
- [ ] **Database Persistence** — Replace in-memory sessions with PostgreSQL / MongoDB
- [ ] **Advanced Analytics** — Key concept extraction, paper sentiment analysis
- [ ] **Collaborative Features** — Multi-user sessions, shared annotations
- [ ] **Export Functionality** — PDF annotation export, citation formatting (BibTeX)
- [ ] **Docker Deployment** — Containerized setup with Docker Compose
- [ ] **Performance Optimization** — CDN integration, query-level caching

---

## 📄 Documentation

| Document | Description |
|----------|-------------|
| [`SYSTEM_DESIGN.md`](./SYSTEM_DESIGN.md) | Full system architecture, API specs, component diagrams |
| [`DESIGN_DOCUMENT.md`](./DESIGN_DOCUMENT.md) | Class, sequence, activity, and state diagrams |
| [`REQUIREMENTS_AND_USE_CASES.md`](./REQUIREMENTS_AND_USE_CASES.md) | Functional & non-functional requirements |
| [`OBJECT_DESIGN.md`](./OBJECT_DESIGN.md) | Object-oriented design documentation |
| [`SPRINT_DETAILS.md`](./SPRINT_DETAILS.md) | Sprint-by-sprint breakdown with diagrams |
| [`TESTING_REPORT.md`](./TESTING_REPORT.md) | Comprehensive testing results |
| [`PROJECT_SUMMARY_FOR_RESUME.md`](./PROJECT_SUMMARY_FOR_RESUME.md) | Project highlights for resume |

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📜 License

This project is developed as part of an academic coursework project.

---

<p align="center">
  Built with ❤️ using FastAPI, React, FAISS, and Multi-LLM AI
</p>
