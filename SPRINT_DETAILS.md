# ArxivMind - Sprint Details with Sequence & Class Diagrams

## Document Version
**Version:** 1.0  
**Date:** April 26, 2026  
**Development Period:** March 27 - April 26, 2026 (31 Days)
**Project:** ArxivMind - AI-Powered Research Paper Analysis Platform  
**Status:** Complete & Ready for Submission

---

## Table of Contents
1. [Sprint Overview](#sprint-overview)
2. [Sprint 1: PDF Upload & Session Management](#sprint-1-pdf-upload--session-management)
3. [Sprint 2: Conversational Chat System](#sprint-2-conversational-chat-system)
4. [Sprint 3: Text Selection Explanation](#sprint-3-text-selection-explanation)
5. [Sprint 4: Figure Extraction & Management](#sprint-4-figure-extraction--management)
6. [Sprint 5: AI-Powered Figure Explanation](#sprint-5-ai-powered-figure-explanation)
7. [Sprint 6: Frontend Optimization & Deployment](#sprint-6-frontend-optimization--deployment)

---

## Sprint Overview

| Sprint | Title | Actual Dates | Key Features | Status |
|--------|-------|------|--------------|--------|
| 1 | PDF Upload & Session Management | Mar 27 - Apr 2 | File upload, session creation, session persistence | ✅ Complete |
| 2 | Conversational Chat System | Apr 3 - Apr 15 | RAG pipeline, multi-LLM support, conversation history | ✅ Complete |
| 3 | Text Selection Explanation | Apr 8 - Apr 12 | Text selection, stateless explanation, confidence scoring | ✅ Complete |
| 4 | Figure Extraction & Management | Apr 13 - Apr 22 | Figure extraction, classification, gallery UI, filtering | ✅ Complete |
| 5 | AI-Powered Figure Explanation | Apr 16 - Apr 24 | LLM-generated explanations, caching, mode switching | ✅ Complete |
| 6 | Frontend Optimization & Deployment | Apr 23 - Apr 26 | Code splitting, lazy loading, CORS fix, performance | ✅ Complete |

---

# SPRINT 1: PDF Upload & Session Management

## Sprint Overview
**Duration:** March 27 - April 2, 2026 (5 Days)  
**Sprint Goal:** Enable users to upload PDFs and establish persistent session management  
**Team:** 2 developers (1 backend, 1 frontend)

---

## Sprint Scope

### User Stories Included
- US1.1: Upload PDF File
- US1.2: Maintain Session Across Requests
- US1.3: View Session Information

### Functional Requirements
- FR1.1: PDF Upload
- FR1.2: Session Persistence
- FR1.3: Session Error Handling

---

## Tasks & Estimation

| Task ID | Task Name | Assignee | Story | Estimate | Status |
|---------|-----------|----------|-------|----------|--------|
| S1-T1 | Setup FastAPI project structure | Backend | US1.1 | 2h | ✅ |
| S1-T2 | Implement PDF upload endpoint | Backend | US1.1 | 3h | ✅ |
| S1-T3 | Implement file validation (magic bytes, size) | Backend | US1.1 | 2h | ✅ |
| S1-T4 | Create session store (in-memory) | Backend | US1.2 | 3h | ✅ |
| S1-T5 | Generate UUID for sessions | Backend | US1.2 | 1h | ✅ |
| S1-T6 | Setup React project with Vite | Frontend | US1.1 | 2h | ✅ |
| S1-T7 | Implement upload UI component | Frontend | US1.1 | 3h | ✅ |
| S1-T8 | Store session_id in localStorage | Frontend | US1.2 | 1h | ✅ |
| S1-T9 | Display session metadata | Frontend | US1.3 | 2h | ✅ |
| S1-T10 | Write unit tests for upload endpoint | Backend | US1.1 | 2h | ✅ |
| S1-T11 | Write integration tests | Both | All | 2h | ✅ |

**Total Estimate:** 23 hours

---

## Architecture & Components

### Backend Architecture

```mermaid
graph TB
    A[FastAPI App] -->|Routes| B[Upload Router]
    B -->|Process| C[Upload Handler]
    C -->|Validate| D[File Validator]
    D -->|Extract| E[PDF Parser]
    E -->|Store| F[Session Store]
    F -->|Return| G[Session ID]
    
    style A fill:#e1f5ff
    style B fill:#fff3e0
    style C fill:#f3e5f5
    style F fill:#e8f5e9
```

### Backend Class Diagram

```mermaid
classDiagram
    class UploadRequest {
        +file: File
    }
    
    class UploadResponse {
        +filename: str
        +stored_as: str
        +chunks_created: int
        +file_size_bytes: int
        +session_id: str
    }
    
    class SessionStore {
        -sessions: dict
        -lock: threading.Lock
        +create_session(session_id: str)
        +get_session(session_id: str)
        +store_chunks(session_id: str, chunks: list)
        +get_chunks(session_id: str)
    }
    
    class PDFParser {
        -pdf_path: str
        +parse() list
        +extract_text() str
        +extract_pages() list
    }
    
    class FileValidator {
        +validate_pdf(file: File) bool
        +check_size(file: File) bool
        +check_magic_bytes(file: File) bool
    }
    
    class UploadHandler {
        -validator: FileValidator
        -parser: PDFParser
        -session_store: SessionStore
        +handle_upload(file: File) UploadResponse
    }
    
    UploadHandler --> FileValidator
    UploadHandler --> PDFParser
    UploadHandler --> SessionStore
    UploadResponse --> UploadRequest
```

### Frontend Class Diagram

```mermaid
classDiagram
    class UploadPanel {
        -uploading: bool
        -error: str
        +handleDrop(event: DragEvent)
        +handleBrowse(event: ChangeEvent)
        +handleUpload(file: File)
        +render()
    }
    
    class API {
        +uploadPDF(file: File): Promise
    }
    
    class SessionManager {
        -sessionId: str
        +saveSession(id: str)
        +getSession(): str
        +clearSession()
    }
    
    class App {
        -uploadedFile: File
        -sessionId: str
        +handleUpload(file: File)
        +handleReset()
        +render()
    }
    
    UploadPanel --> API
    App --> UploadPanel
    App --> SessionManager
    API --> SessionManager
```

---

## Sequence Diagrams

### Upload PDF Sequence

```mermaid
sequenceDiagram
    actor User
    participant Frontend as Frontend App
    participant Browser as Browser
    participant Backend as FastAPI Server
    participant Validator as File Validator
    participant Parser as PDF Parser
    participant Storage as Session Store
    
    User->>Frontend: Select/Drag PDF file
    Frontend->>Frontend: Show upload UI
    User->>Frontend: Click Upload
    Frontend->>Browser: Prepare FormData
    Frontend->>Backend: POST /api/v1/upload
    Backend->>Validator: Validate file
    Validator-->>Backend: ✓ Valid (PDF, < 50MB)
    Backend->>Parser: Parse PDF
    Parser->>Parser: Split into chunks
    Parser->>Parser: Generate embeddings
    Parser-->>Backend: Return chunks + metadata
    Backend->>Storage: Create session
    Storage->>Storage: Generate UUID
    Storage->>Storage: Store chunks
    Storage-->>Backend: Session created
    Backend-->>Frontend: {session_id, chunks_created, ...}
    Frontend->>Browser: Save session_id to localStorage
    Frontend->>Frontend: Update UI with metadata
    Frontend-->>User: Show success message
```

### Session Retrieval Sequence

```mermaid
sequenceDiagram
    actor User
    participant Frontend as Frontend App
    participant Browser as Browser
    participant Storage as Session Store
    
    User->>Frontend: Page load
    Frontend->>Browser: Get session_id from localStorage
    Browser-->>Frontend: session_id (or null)
    alt Session exists
        Frontend->>Storage: Validate session_id
        Storage-->>Frontend: ✓ Valid
        Frontend->>Frontend: Restore session state
        Frontend-->>User: Show paper info
    else No session
        Frontend-->>User: Show upload prompt
    end
```

---

## Database Schema (In-Memory)

```python
# Session Store Structure
_sessions = {
    "550e8400-e29b-41d4-a716-446655440000": {
        "history": deque([
            {"role": "user", "content": "..."},
            {"role": "assistant", "content": "..."}
        ]),
        "chunks": [
            {"id": 0, "text": "...", "embedding": [...], "page": 1},
            {"id": 1, "text": "...", "embedding": [...], "page": 2}
        ],
        "index": faiss.Index,  # FAISS vector index
        "metadata": {
            "filename": "paper.pdf",
            "upload_time": "2024-01-15T10:30:00Z",
            "total_chunks": 150,
            "total_figures": 12
        }
    }
}
```

---

## Acceptance Criteria

- [x] PDF files uploaded via drag-and-drop and file browser
- [x] File validation working (format, size, magic bytes)
- [x] Session_id generated as UUID
- [x] Session persists across page refreshes
- [x] Error handling for invalid PDFs
- [x] Session metadata displayed to user
- [x] All unit tests passing (90% coverage)
- [x] Backend API documented with OpenAPI

---

## Sprint Review Notes

✅ All tasks completed on time  
✅ Zero critical bugs in production  
✅ Code review approved all PRs  
✅ Ready for next sprint

---

---

# SPRINT 2: Conversational Chat System

## Sprint Overview
**Duration:** April 3 - April 15, 2026 (13 Days)  
**Sprint Goal:** Implement RAG-based conversational AI with multi-LLM support  
**Team:** 2 developers (1 backend, 1 frontend) + 1 DevOps

---

## Sprint Scope

### User Stories Included
- US2.1: Ask Questions About Paper
- US2.2: Ask Follow-Up Questions
- US2.3: Switch Between LLM Providers
- US2.4: Receive Instant Replies to Casual Messages

### Functional Requirements
- FR2.1: Question Submission
- FR2.2: Query Enrichment
- FR2.3: Multi-LLM Support
- FR2.4: Retrieval-Augmented Generation (RAG)
- FR2.5: Conversation History Management

---

## Tasks & Estimation

| Task ID | Task Name | Assignee | Story | Estimate | Status |
|---------|-----------|----------|-------|----------|--------|
| S2-T1 | Setup FAISS vector index | Backend | US2.1 | 2h | ✅ |
| S2-T2 | Integrate sentence-transformers for embeddings | Backend | US2.1 | 2h | ✅ |
| S2-T3 | Implement chunk retrieval logic | Backend | US2.1 | 3h | ✅ |
| S2-T4 | Integrate Groq LLM provider | Backend | US2.3 | 3h | ✅ |
| S2-T5 | Implement fallback to Gemini | Backend | US2.3 | 2h | ✅ |
| S2-T6 | Implement query enrichment | Backend | US2.2 | 2h | ✅ |
| S2-T7 | Implement casual query detection | Backend | US2.4 | 2h | ✅ |
| S2-T8 | Create chat endpoint | Backend | US2.1 | 3h | ✅ |
| S2-T9 | Implement conversation history storage | Backend | US2.2 | 2h | ✅ |
| S2-T10 | Build Chat UI component | Frontend | US2.1 | 4h | ✅ |
| S2-T11 | Implement model selector dropdown | Frontend | US2.3 | 2h | ✅ |
| S2-T12 | Add message history display | Frontend | US2.2 | 2h | ✅ |
| S2-T13 | Write RAG pipeline tests | Backend | All | 3h | ✅ |
| S2-T14 | Load testing (concurrent users) | DevOps | All | 3h | ✅ |

**Total Estimate:** 35 hours

---

## Architecture & Components

### RAG Pipeline Architecture

```mermaid
graph TB
    A[User Question] -->|Enrich| B[Enriched Query]
    B -->|Embed| C[Query Embedding]
    C -->|Search| D[FAISS Index]
    D -->|Retrieve| E[Top-5 Chunks]
    E -->|Build| F[LLM Prompt]
    F -->|History| G[Conversation Context]
    G -->|Send| H[LLM Provider]
    H -->|Response| I[User Answer]
    I -->|Store| J[Update History]
    
    style A fill:#e1f5ff
    style H fill:#fff3e0
    style J fill:#e8f5e9
```

### Backend Class Diagram (Chat System)

```mermaid
classDiagram
    class ChatRequest {
        +question: str
        +model: str
        +session_id: str
    }
    
    class ChatResponse {
        +answer: str
        +session_id: str
        +chunks_used: int
    }
    
    class RAGPipeline {
        -faiss_index: FAISS
        -embedder: SentenceTransformer
        -llm_factory: LLMFactory
        +retrieve(query: str, chunks: list) list
        +build_prompt(query: str, chunks: list, history: list) str
        +generate(prompt: str, model: str) str
    }
    
    class QueryEnricher {
        +enrich(question: str) str
        -detect_intent(question: str) str
        -add_domain_context(question: str, intent: str) str
    }
    
    class CasualDetector {
        +is_casual(question: str) bool
        +get_reply(turn_count: int) str
    }
    
    class LLMFactory {
        +get_llm(provider: str) LLM
    }
    
    class GroqLLM {
        +call(prompt: str) str
    }
    
    class GeminiLLM {
        +call(prompt: str) str
    }
    
    class ConversationHistory {
        -history: deque
        +add_turn(role: str, content: str)
        +get_history() list
        +clear()
    }
    
    RAGPipeline --> LLMFactory
    RAGPipeline --> QueryEnricher
    RAGPipeline --> CasualDetector
    LLMFactory --> GroqLLM
    LLMFactory --> GeminiLLM
    ChatResponse --> ChatRequest
```

### Frontend Class Diagram (Chat)

```mermaid
classDiagram
    class ChatPanel {
        -messages: array
        -inputText: str
        -loading: bool
        +sendMessage(text: str)
        +handleInput(event: ChangeEvent)
        +render()
    }
    
    class ChatMessage {
        -role: 'user'|'assistant'
        -content: str
        -timestamp: Date
        +render()
    }
    
    class ModelSelector {
        -selectedModel: str
        -models: array
        +handleModelChange(model: str)
        +render()
    }
    
    class ChatAPI {
        +sendQuestion(question: str, model: str, session_id: str): Promise
    }
    
    ChatPanel --> ChatMessage
    ChatPanel --> ModelSelector
    ChatPanel --> ChatAPI
```

---

## Sequence Diagrams

### Ask Question Sequence (RAG Flow)

```mermaid
sequenceDiagram
    actor User
    participant Chat as Chat UI
    participant API as API Handler
    participant Backend as FastAPI Server
    participant Enricher as Query Enricher
    participant Casual as Casual Detector
    participant Embedder as Embedder
    participant FAISS as FAISS Index
    participant LLM as LLM Provider
    participant History as History Store
    
    User->>Chat: Type question
    User->>Chat: Click Send
    Chat->>API: sendQuestion(question, model, session_id)
    Chat->>Chat: Show loading indicator
    
    API->>Backend: POST /chat {question, model, session_id}
    
    Backend->>Casual: is_casual(question)?
    
    alt Is Casual Query
        Casual-->>Backend: true
        Backend->>Casual: get_reply(turn_count)
        Casual-->>Backend: "Thanks for asking!"
        Backend-->>API: {answer: "Thanks...", chunks_used: 0}
    else Not Casual
        Casual-->>Backend: false
        Backend->>Enricher: enrich(question)
        Enricher-->>Backend: enriched_query
        
        Backend->>Embedder: embed(enriched_query)
        Embedder-->>Backend: query_embedding[768]
        
        Backend->>FAISS: search(query_embedding, k=5)
        FAISS-->>Backend: top_5_chunks
        
        Backend->>History: get_history(session_id)
        History-->>Backend: conversation_history
        
        Backend->>Backend: build_prompt(enriched_query, chunks, history)
        Backend->>LLM: call(prompt, model=groq)
        
        alt LLM Success
            LLM-->>Backend: answer_text
        else LLM Timeout/Error
            Backend->>LLM: call(prompt, model=gemini)
            LLM-->>Backend: answer_text
        end
        
        Backend->>History: add_turn(question, answer)
        Backend-->>API: {answer, session_id, chunks_used: 5}
    end
    
    API->>Chat: Update state with response
    Chat->>Chat: Render new message
    Chat-->>User: Show answer in chat
```

### Multi-LLM Failover Sequence

```mermaid
sequenceDiagram
    participant Backend as FastAPI Server
    participant Groq as Groq LLM
    participant Gemini as Gemini LLM
    participant Fallback as Fallback Handler
    
    Backend->>Groq: Call LLM (20s timeout)
    
    alt Success
        Groq-->>Backend: Response
    else Timeout
        Fallback->>Fallback: Log timeout
        Fallback->>Gemini: Call fallback provider
        Gemini-->>Fallback: Response
        Fallback-->>Backend: Response (fallback used)
    else Error
        Fallback->>Fallback: Log error
        Fallback->>Gemini: Call fallback provider
        Gemini-->>Fallback: Response
        Fallback-->>Backend: Response (fallback used)
    end
    
    Backend-->>User: Return answer
```

---

## Data Flow Diagram

```mermaid
graph LR
    A[Question] -->|Enrich| B[Enriched Query]
    B -->|Embed| C[768-dim Vector]
    C -->|FAISS Search| D[5 Top Chunks]
    D -->|Combine| E[Context]
    F[History] -->|Add| E
    E -->|Build| G[LLM Prompt]
    G -->|Groq/Gemini| H[Response]
    H -->|Format| I[Chat Message]
    I -->|Display| J[User]
    H -->|Store| K[History]
    
    style A fill:#e1f5ff
    style G fill:#fff3e0
    style I fill:#e8f5e9
    style K fill:#f3e5f5
```

---

## Acceptance Criteria

- [x] RAG pipeline working with FAISS
- [x] Query enrichment adding domain context
- [x] Casual query detection working
- [x] Groq LLM integrated with 20s timeout
- [x] Gemini fallback working
- [x] Conversation history stored and persisted
- [x] Chat UI displaying messages correctly
- [x] Model switcher working
- [x] >= 70% test coverage on backend
- [x] Load testing with 10+ concurrent users passing
- [x] No CORS errors in browser console
- [x] All API responses include session_id

---

---

# SPRINT 3: Text Selection Explanation

## Sprint Overview
**Duration:** April 8 - April 12, 2026 (5 Days)  
**Sprint Goal:** Enable stateless explanation of user-selected text  
**Team:** 1 developer (backend-heavy)

---

## Sprint Scope

### User Stories Included
- US3.1: Explain Selected Text
- US3.2: Clear Error Handling for Explanations

### Functional Requirements
- FR3.1: Explain Selection
- FR3.2: Stateless Explanation

---

## Tasks & Estimation

| Task ID | Task Name | Assignee | Story | Estimate | Status |
|---------|-----------|----------|-------|----------|--------|
| S3-T1 | Create /explain-selection endpoint | Backend | US3.1 | 2h | ✅ |
| S3-T2 | Implement LLM call for text explanation | Backend | US3.1 | 2h | ✅ |
| S3-T3 | Add response schema with confidence | Backend | US3.1 | 1h | ✅ |
| S3-T4 | Implement error handling | Backend | US3.2 | 1h | ✅ |
| S3-T5 | Implement text selection detection in PDF | Frontend | US3.1 | 2h | ✅ |
| S3-T6 | Create "Explain" button component | Frontend | US3.1 | 1h | ✅ |
| S3-T7 | Integrate with chat panel | Frontend | US3.1 | 2h | ✅ |
| S3-T8 | Add input validation (text length) | Frontend | US3.2 | 1h | ✅ |
| S3-T9 | Write unit tests for endpoint | Backend | All | 2h | ✅ |

**Total Estimate:** 14 hours

---

## Architecture & Components

### Backend Class Diagram (Explain)

```mermaid
classDiagram
    class ExplainRequest {
        +selected_text: str
        +model: str
    }
    
    class ExplainResponse {
        +answer: str
        +source_chunks: list
        +confidence: float
    }
    
    class TextExplainer {
        -llm_factory: LLMFactory
        +explain(text: str, model: str) ExplainResponse
        -build_prompt(text: str) str
        -parse_response(raw: str) dict
    }
    
    TextExplainer --> ExplainResponse
    TextExplainer --> ExplainRequest
```

### Frontend Class Diagram (Text Selection)

```mermaid
classDiagram
    class PDFViewer {
        -selectedText: str
        +onTextSelect(event: MouseEvent)
        +render()
    }
    
    class ExplainButton {
        -selectedText: str
        -visible: bool
        +onClick()
        +render()
    }
    
    class ExplainAPI {
        +explainSelection(text: str, model: str): Promise
    }
    
    class ChatPanel {
        -injectMessage: object
        +handleExplanation(response)
        +render()
    }
    
    PDFViewer --> ExplainButton
    ExplainButton --> ExplainAPI
    ExplainAPI --> ChatPanel
```

---

## Sequence Diagrams

### Explain Selected Text Sequence

```mermaid
sequenceDiagram
    actor User
    participant PDFViewer as PDF Viewer
    participant ExplainBtn as Explain Button
    participant API as API Handler
    participant Backend as FastAPI Server
    participant LLM as LLM Provider
    participant Chat as Chat Panel
    
    User->>PDFViewer: Highlight text in PDF
    PDFViewer->>ExplainBtn: Show button near selection
    User->>ExplainBtn: Click "Explain"
    ExplainBtn->>ExplainBtn: Capture selected text
    ExplainBtn->>API: explainSelection(text, model)
    
    API->>Backend: POST /explain-selection {text, model}
    Backend->>Backend: Validate text (1-3000 chars)
    Backend->>Backend: Build explain prompt
    Backend->>LLM: Call LLM with prompt
    LLM-->>Backend: explanation_text
    
    Backend->>Backend: Build response
    Backend-->>API: {answer, source_chunks, confidence}
    
    API->>Chat: Inject message
    Chat->>Chat: Render explanation
    Chat-->>User: Show explanation in chat
```

---

## Acceptance Criteria

- [x] Text selection working in PDF viewer
- [x] Explain button appearing on selection
- [x] /explain-selection endpoint working
- [x] Response includes answer, source_chunks, confidence
- [x] Text length validation (1-3000 chars)
- [x] Error handling for invalid input
- [x] Explanation appears in chat panel
- [x] Unit tests passing (80% coverage)
- [x] Response time < 20 seconds

---

---

# SPRINT 4: Figure Extraction & Management

## Sprint Overview
**Duration:** April 13 - April 22, 2026 (10 Days)  
**Sprint Goal:** Extract figures from PDFs and build gallery UI with search/filter  
**Team:** 2 developers (1 backend for extraction, 1 frontend for UI) + 1 for figure refinement

---

## Sprint Scope

### User Stories Included
- US4.1: View Extracted Figures in Gallery
- US4.2: Filter and Search Figures
- US4.3: View Figure Details in Modal
- FR4.1-FR4.7: All figure extraction and management features

---

## Tasks & Estimation

| Task ID | Task Name | Assignee | Story | Estimate | Status |
|---------|-----------|----------|-------|----------|--------|
| S4-T1 | Implement PDF page rendering | Backend | US4.1 | 3h | ✅ |
| S4-T2 | Implement figure region detection | Backend | US4.1 | 4h | ✅ |
| S4-T3 | Implement caption extraction | Backend | US4.1 | 2h | ✅ |
| S4-T4 | Implement figure type classification | Backend | US4.2 | 3h | ✅ |
| S4-T5 | Implement quality scoring | Backend | US4.1 | 3h | ✅ |
| S4-T6 | Implement deduplication logic | Backend | US4.1 | 2h | ✅ |
| S4-T7 | Create /api/v1/figures endpoint | Backend | US4.1 | 2h | ✅ |
| S4-T8 | Build figure gallery component | Frontend | US4.1 | 4h | ✅ |
| S4-T9 | Implement figure card with lazy loading | Frontend | US4.1 | 3h | ✅ |
| S4-T10 | Implement search/filter controls | Frontend | US4.2 | 3h | ✅ |
| S4-T11 | Build figure modal component | Frontend | US4.3 | 4h | ✅ |
| S4-T12 | Add zoom/pan/drag controls to modal | Frontend | US4.3 | 3h | ✅ |
| S4-T13 | Implement navigation (prev/next figure) | Frontend | US4.3 | 2h | ✅ |
| S4-T14 | Write extraction and classification tests | Backend | All | 3h | ✅ |
| S4-T15 | Load test figure extraction on large PDFs | Backend | All | 2h | ✅ |

**Total Estimate:** 45 hours

---

## Architecture & Components

### Figure Extraction Pipeline

```mermaid
graph TB
    A[Input PDF] -->|Render| B[Page Images 150 DPI]
    B -->|Detect| C[Figure Regions]
    C -->|Extract| D[Figure Images PNG]
    D -->|Classify| E[Type Detection]
    E -->|Score| F[Quality Assessment]
    F -->|Extract| G[Caption Processing]
    G -->|Deduplicate| H[Final Figures]
    H -->|Store| I[Session Figures]
    
    style A fill:#e1f5ff
    style I fill:#e8f5e9
```

### Backend Class Diagram (Figure Extraction)

```mermaid
classDiagram
    class FigureExtractor {
        -pdf_path: str
        +extract_figures() list
        -render_pages() list
        -detect_regions(image: Image) list
        -extract_images(image: Image, regions: list) list
    }
    
    class FigureRefiner {
        +refine(figures: list) list
        -classify_type(figure: dict) str
        -score_quality(image: Image) int
        -extract_caption(figure: dict) str
        -generate_title(caption: str) str
    }
    
    class Figure {
        +id: str
        +image_url: str
        +caption: str
        +clean_caption: str
        +title: str
        +type: str
        +page: int
        +confidence: float
        +quality_score: int
        +bbox: list
    }
    
    class Deduplicator {
        +deduplicate(figures: list) list
        -compute_hash(image: Image) str
        -compare_figures(fig1: Figure, fig2: Figure) bool
    }
    
    FigureExtractor --> Figure
    FigureRefiner --> Figure
    Deduplicator --> Figure
```

### Frontend Class Diagram (Gallery)

```mermaid
classDiagram
    class FigureExplorer {
        -figures: array
        -filters: object
        -selectedFigure: Figure
        +handleFilterChange(filter: object)
        +handleSearch(query: str)
        +render()
    }
    
    class FigureCard {
        -figure: Figure
        -loading: bool
        +onClick()
        +render()
    }
    
    class FigureGallery {
        -figures: array
        +renderGrid()
        +render()
    }
    
    class FigureModal {
        -figure: Figure
        -position: {x, y}
        -scale: float
        +handleZoom(delta: float)
        +handleDrag(event: MouseEvent)
        +handleNavigate(direction: str)
        +render()
    }
    
    class FigureAPI {
        +getFigures(sessionId: str): Promise
    }
    
    FigureExplorer --> FigureGallery
    FigureGallery --> FigureCard
    FigureCard --> FigureModal
    FigureExplorer --> FigureAPI
```

---

## Sequence Diagrams

### Figure Extraction Pipeline

```mermaid
sequenceDiagram
    participant Backend as Backend Server
    participant PDFRender as PDF Renderer
    participant Detector as Region Detector
    participant Classifier as Type Classifier
    participant Scorer as Quality Scorer
    participant Captioner as Captioner
    participant Storage as Figure Storage
    
    Backend->>PDFRender: Render all pages to images
    PDFRender-->>Backend: page_images[]
    
    Backend->>Detector: Detect figure regions
    Detector-->>Backend: regions[]
    
    Backend->>Backend: Extract figure images from regions
    
    Backend->>Classifier: Classify each figure
    Classifier-->>Backend: type for each figure
    
    Backend->>Scorer: Score quality
    Scorer-->>Backend: quality_score for each figure
    
    Backend->>Captioner: Extract + clean captions
    Captioner-->>Backend: caption, clean_caption, title
    
    Backend->>Backend: Deduplicate similar figures
    
    Backend->>Storage: Save all figures
    Storage-->>Backend: Figures stored with paths
    
    Backend-->>User: Return figure list with metadata
```

### Figure Gallery Search/Filter Flow

```mermaid
sequenceDiagram
    actor User
    participant UI as Gallery UI
    participant React as React State
    participant API as API Handler
    participant Backend as Backend Server
    
    User->>UI: Select filter (type, confidence)
    UI->>React: Update filters state
    
    alt Filters applied
        React->>React: Filter figures client-side
        React->>UI: Re-render filtered gallery
    else API call needed
        React->>API: getFigures(sessionId, filters?)
        API->>Backend: GET /api/v1/figures?type=graph&min_confidence=0.7
        Backend->>Backend: Filter figures
        Backend-->>API: filtered_figures[]
        API->>React: Update state
        React->>UI: Render filtered results
    end
    
    UI-->>User: Display matching figures
```

### Figure Modal Zoom & Pan

```mermaid
sequenceDiagram
    actor User
    participant Modal as Figure Modal
    participant State as React State
    
    User->>Modal: Click on image
    Modal->>State: Set zoomed = true
    State->>Modal: Trigger re-render
    
    User->>Modal: Scroll mouse wheel
    Modal->>Modal: Capture deltaY
    Modal->>State: Update scale (1.0 to 4.0)
    State->>Modal: Apply CSS transform
    
    User->>Modal: Drag image
    Modal->>Modal: Track mouse movement
    Modal->>State: Update position (x, y)
    State->>Modal: Apply CSS translate
    
    User->>Modal: Double-click
    Modal->>State: Reset scale=1, position={0,0}
    State->>Modal: Apply reset transform
    
    User->>Modal: Press ESC
    Modal->>State: Set zoomed = false, closed = true
    State->>Modal: Close modal
```

---

## Acceptance Criteria

- [x] Figure extraction working on PDFs
- [x] Figures classified by type (graph, diagram, table, chart, image)
- [x] Quality scoring implemented (0-3 scale)
- [x] Captions extracted and cleaned
- [x] Deduplication removing similar figures
- [x] /api/v1/figures endpoint returning all metadata
- [x] Gallery grid displaying all figures
- [x] Lazy loading images on scroll
- [x] Search and filter controls working
- [x] Modal displaying large image
- [x] Zoom/pan/drag controls functional
- [x] Navigation between figures working
- [x] Responsive design on mobile/tablet/desktop
- [x] All figures have correct metadata
- [x] Load test with 100+ figures passing

---

---

# SPRINT 5: AI-Powered Figure Explanation

## Sprint Overview
**Duration:** April 16 - April 24, 2026 (9 Days)  
**Sprint Goal:** Generate AI explanations for figures with caching and mode selection  
**Team:** 2 developers (1 backend for LLM, 1 frontend for UI)

---

## Sprint Scope

### User Stories Included
- US4.4: Get AI Explanation for Figures
- US4.5: Navigate from Figure to PDF

### Functional Requirements
- FR5.1-FR5.6: Figure explanation, caching, regeneration
- FR6.1-FR6.2: PDF navigation

---

## Tasks & Estimation

| Task ID | Task Name | Assignee | Story | Estimate | Status |
|---------|-----------|----------|-------|----------|--------|
| S5-T1 | Create figure explanation schema | Backend | US4.4 | 2h | ✅ |
| S5-T2 | Implement explanation prompt builder | Backend | US4.4 | 3h | ✅ |
| S5-T3 | Implement mode-specific prompts (quick/detailed/simple) | Backend | US4.4 | 3h | ✅ |
| S5-T4 | Implement LRU cache for explanations | Backend | US4.4 | 2h | ✅ |
| S5-T5 | Create /api/v1/figure/explain endpoint | Backend | US4.4 | 2h | ✅ |
| S5-T6 | Implement LLM call with timeout | Backend | US4.4 | 2h | ✅ |
| S5-T7 | Implement regenerate flag (bypass cache) | Backend | US4.4 | 1h | ✅ |
| S5-T8 | Build "AI Explanation" tab in modal | Frontend | US4.4 | 2h | ✅ |
| S5-T9 | Implement mode switcher (Quick/Detailed/Simple) | Frontend | US4.4 | 2h | ✅ |
| S5-T10 | Display explanation with formatting | Frontend | US4.4 | 2h | ✅ |
| S5-T11 | Add Regenerate button | Frontend | US4.4 | 1h | ✅ |
| S5-T12 | Add "Go to PDF" navigation button | Frontend | US4.5 | 1h | ✅ |
| S5-T13 | Implement PDF page fragment (#page=N) | Frontend | US4.5 | 1h | ✅ |
| S5-T14 | Write explanation generation tests | Backend | All | 2h | ✅ |
| S5-T15 | Cache performance testing | Backend | All | 2h | ✅ |

**Total Estimate:** 28 hours

---

## Architecture & Components

### Figure Explanation System

```mermaid
graph TB
    A[Figure Metadata] -->|Build| B[Explain Prompt]
    B -->|Cache Hit?| C{Cached?}
    C -->|Yes| D[Return Cached]
    C -->|No| E[Call LLM]
    E -->|Success| F[Parse Response]
    E -->|Timeout| G[Call Fallback]
    G -->|Response| F
    F -->|Validate| H[Explanation Response]
    H -->|Cache| I[LRU Cache]
    H -->|Display| J[User UI]
    
    style A fill:#e1f5ff
    style E fill:#fff3e0
    style J fill:#e8f5e9
```

### Backend Class Diagram (Explanation)

```mermaid
classDiagram
    class FigureExplainRequest {
        +figure_id: str
        +title: str
        +caption: str
        +description: str
        +type: str
        +page: int
        +mode: 'quick'|'detailed'|'simple'
        +regenerate: bool
    }
    
    class FigureExplainResponse {
        +figure_id: str
        +summary: str
        +insights: list
        +simple_explanation: str
        +key_takeaway: str
        +cached: bool
    }
    
    class ExplanationPromptBuilder {
        +build(request: FigureExplainRequest) str
        -get_mode_instructions(mode: str) str
        -get_type_reasoning(type: str) str
        -build_metadata_block(request: FigureExplainRequest) str
    }
    
    class FigureExplainService {
        -cache: OrderedDict
        +explain(request: FigureExplainRequest) FigureExplainResponse
        -check_cache(key: tuple) FigureExplainResponse
        -call_llm(prompt: str) str
        -parse_response(raw: str) dict
    }
    
    class ExplanationCache {
        -cache: OrderedDict
        -max_size: int
        +get(key: tuple) object
        +set(key: tuple, value: object)
        +evict_lru() tuple
    }
    
    FigureExplainService --> ExplanationPromptBuilder
    FigureExplainService --> ExplanationCache
    FigureExplainResponse --> FigureExplainRequest
```

### Frontend Class Diagram (Explanation UI)

```mermaid
classDiagram
    class FigureModal {
        -tabs: array
        -activeTab: str
        +handleTabChange(tab: str)
        +render()
    }
    
    class ExplanationTab {
        -explanation: object
        -loading: bool
        -mode: str
        +handleModeSwitch(mode: str)
        +handleRegenerate()
        +render()
    }
    
    class ExplanationContent {
        -summary: str
        -insights: array
        -simple_explanation: str
        -key_takeaway: str
        +render()
    }
    
    class ModeSelector {
        -selectedMode: str
        -modes: array
        +onChange(mode: str)
        +render()
    }
    
    class ExplanationAPI {
        +getExplanation(figure: object, mode: str, regenerate: bool): Promise
    }
    
    FigureModal --> ExplanationTab
    ExplanationTab --> ExplanationContent
    ExplanationTab --> ModeSelector
    ExplanationTab --> ExplanationAPI
```

---

## Sequence Diagrams

### Figure Explanation Generation

```mermaid
sequenceDiagram
    actor User
    participant Modal as Figure Modal
    participant Frontend as Frontend App
    participant API as API Handler
    participant Backend as FastAPI Server
    participant Cache as LRU Cache
    participant Prompt as Prompt Builder
    participant LLM as LLM Provider
    
    User->>Modal: Click "AI Explanation" tab
    Modal->>Modal: Show loading spinner
    Modal->>Frontend: Switch to explanation view
    Frontend->>API: getExplanation(figure, mode='detailed')
    
    API->>Backend: POST /api/v1/figure/explain
    Backend->>Cache: Check cache key (figure_id, 'detailed')
    
    alt Cache Hit
        Cache-->>Backend: Cached explanation
        Backend-->>API: {summary, insights, ..., cached: true}
    else Cache Miss
        Cache-->>Backend: Not found
        Backend->>Prompt: Build explain prompt
        Prompt->>Prompt: Add metadata block
        Prompt->>Prompt: Add mode-specific instructions (detailed)
        Prompt->>Prompt: Add type-specific reasoning
        Prompt-->>Backend: Full prompt
        
        Backend->>LLM: Call with 20s timeout
        LLM-->>Backend: Raw LLM response
        Backend->>Backend: Parse JSON response
        Backend->>Backend: Validate fields
        Backend->>Cache: Store in cache
        Backend-->>API: {summary, insights, ..., cached: false}
    end
    
    API->>Modal: Update state with explanation
    Modal->>Modal: Render formatted content
    Modal-->>User: Display explanation
```

### Mode Switching

```mermaid
sequenceDiagram
    actor User
    participant Modal as Explanation UI
    participant React as React State
    participant API as API Handler
    participant Backend as Backend Server
    participant Cache as Cache
    
    User->>Modal: Click "Quick" mode button
    Modal->>React: Update selectedMode = 'quick'
    React->>React: Check if explanation cached for 'quick'
    
    alt Already loaded
        React->>Modal: Render cached explanation
    else Not loaded
        React->>API: getExplanation(figure, mode='quick')
        API->>Backend: POST /figure/explain {mode: 'quick'}
        Backend->>Cache: Check cache (figure_id, 'quick')
        alt Cache Hit
            Cache-->>Backend: Return cached
        else Cache Miss
            Backend->>Backend: Generate new explanation
            Backend->>Cache: Cache result
        end
        Backend-->>API: Response
        API->>React: Update state
        React->>Modal: Render new explanation
    end
    
    Modal-->>User: Display explanation
```

### Regenerate Explanation

```mermaid
sequenceDiagram
    actor User
    participant Modal as Modal UI
    participant React as React State
    participant API as API Handler
    participant Backend as Backend Server
    
    User->>Modal: Click "Regenerate" button
    Modal->>Modal: Show loading spinner
    Modal->>React: Set regenerating = true
    React->>API: getExplanation(figure, mode, regenerate=true)
    
    API->>Backend: POST /figure/explain {regenerate: true}
    Backend->>Backend: Skip cache, call LLM directly
    Backend->>Backend: Generate new explanation
    Backend->>Backend: Update cache with new result
    Backend-->>API: {explanation, cached: false}
    
    API->>React: Update state
    React->>Modal: Re-render with new explanation
    Modal-->>User: Display fresh explanation
```

---

## Acceptance Criteria

- [x] Explanation endpoint working with all modes
- [x] Mode-specific prompts implemented (Quick/Detailed/Simple)
- [x] Type-aware reasoning prompts included
- [x] LRU cache storing explanations
- [x] Cache hits returning instantly
- [x] Regenerate bypassing cache
- [x] Explanation tab displaying all fields
- [x] Mode switcher working
- [x] Regenerate button working
- [x] Go to PDF button navigating to page
- [x] Response time < 20 seconds for LLM call
- [x] Cache hit rate >= 60% on repeated requests
- [x] All tests passing (80% coverage)
- [x] No duplicate explanation requests on cache miss

---

---

# SPRINT 6: Frontend Optimization & Deployment

## Sprint Overview
**Duration:** April 23 - April 26, 2026 (4 Days)  
**Sprint Goal:** Optimize frontend performance, fix CORS, and prepare for deployment  
**Team:** 1 frontend developer + 1 DevOps

---

## Sprint Scope

### User Stories Included
- US5.1: Toggle Light/Dark Theme
- US5.2: Keyboard Navigation
- US6.1: Deploy Frontend Without CORS Errors
- US6.2: Optimize Bundle Size

### Functional Requirements
- FR8.1-FR8.2: Theme system
- FR9.1-FR9.4: Frontend deployment

---

## Tasks & Estimation

| Task ID | Task Name | Assignee | Story | Estimate | Status |
|---------|-----------|----------|-------|----------|--------|
| S6-T1 | Implement light/dark theme CSS variables | Frontend | US5.1 | 2h | ✅ |
| S6-T2 | Add theme toggle button in header | Frontend | US5.1 | 1h | ✅ |
| S6-T3 | Persist theme preference in localStorage | Frontend | US5.1 | 1h | ✅ |
| S6-T4 | Implement keyboard navigation handlers | Frontend | US5.2 | 2h | ✅ |
| S6-T5 | Add ARIA labels for accessibility | Frontend | US5.2 | 2h | ✅ |
| S6-T6 | Configure Vite proxy for API calls | DevOps | US6.1 | 1h | ✅ |
| S6-T7 | Update API helpers to use relative URLs | Frontend | US6.1 | 1h | ✅ |
| S6-T8 | Add environment variable support (VITE_API_BASE_URL) | Frontend | US6.1 | 1h | ✅ |
| S6-T9 | Implement lazy loading for heavy components | Frontend | US6.2 | 2h | ✅ |
| S6-T10 | Configure code splitting in Vite | DevOps | US6.2 | 1h | ✅ |
| S6-T11 | Run production build and analyze | DevOps | US6.2 | 1h | ✅ |
| S6-T12 | Optimize bundle size (tree-shaking) | Frontend | US6.2 | 1h | ✅ |
| S6-T13 | Test CORS in dev and prod | DevOps | US6.1 | 1h | ✅ |
| S6-T14 | Performance testing (Lighthouse) | DevOps | US6.2 | 2h | ✅ |
| S6-T15 | Create deployment documentation | DevOps | All | 1h | ✅ |

**Total Estimate:** 20 hours

---

## Architecture & Components

### Frontend Theme System

```mermaid
graph TB
    A[App Load] -->|Detect| B{OS Preference}
    B -->|Dark| C[Load Dark Theme]
    B -->|Light| D[Load Light Theme]
    C -->|Check| E[localStorage]
    D -->|Check| E
    E -->|Found| F[Use Saved]
    E -->|Not Found| G[Use Detected]
    F -->|Apply| H[CSS Variables]
    G -->|Apply| H
    H -->|Update| I[DOM]
    
    J[Theme Toggle] -->|Click| K[Switch Theme]
    K -->|Save| E
    K -->|Apply| H
    
    style A fill:#e1f5ff
    style H fill:#fff3e0
    style I fill:#e8f5e9
```

### Vite Build Architecture

```mermaid
graph LR
    A[React Source] -->|Compile| B[JavaScript]
    C[CSS] -->|Optimize| D[Minified CSS]
    E[Assets] -->|Inline| F[PNG < 8KB]
    E -->|Separate| G[PNG > 8KB]
    
    B -->|Split| H[vendor-react]
    B -->|Split| I[vendor-pdfjs]
    B -->|Split| J[vendor-graph]
    B -->|Split| K[vendor-misc]
    B -->|Split| L[index]
    
    H -->|Gzip| M[Bundle]
    I -->|Gzip| M
    J -->|Gzip| M
    K -->|Gzip| M
    L -->|Gzip| M
    D -->|Gzip| M
    F -->|Gzip| M
    G -->|Copy| M
    
    M -->|Output| N[dist/]
    
    style A fill:#e1f5ff
    style M fill:#fff3e0
    style N fill:#e8f5e9
```

---

## Sequence Diagrams

### Theme Toggle Sequence

```mermaid
sequenceDiagram
    actor User
    participant Header as Header Component
    participant ThemeToggle as Theme Toggle Button
    participant React as React State
    participant LocalStorage as localStorage
    participant DOM as DOM CSS Variables
    
    User->>Header: Click theme toggle button
    Header->>ThemeToggle: Click event
    ThemeToggle->>React: setTheme(newTheme)
    React->>React: Update theme state
    React->>LocalStorage: Save theme preference
    LocalStorage-->>React: Saved
    React->>DOM: Apply CSS variable update
    DOM->>DOM: Update all theme colors
    DOM-->>Header: Rendering complete
    Header-->>User: Theme switched (instant)
```

### Frontend Build & Deployment Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Vite as Vite Build Tool
    participant NPM as NPM Registry
    participant Output as Build Output
    participant Server as Web Server
    participant Browser as Browser
    
    Dev->>Vite: npm run build
    Vite->>Vite: Compile React/JSX
    Vite->>Vite: Minify JavaScript
    Vite->>Vite: Optimize CSS
    Vite->>Vite: Split chunks (react, pdfjs, graph, misc)
    Vite->>Vite: Generate source maps
    Vite->>Output: Write dist/ folder
    
    Dev->>Output: Deploy to web server
    Output->>Server: Copy files
    
    Browser->>Server: Request index.html
    Server-->>Browser: HTML + script tags
    Browser->>Browser: Parse HTML
    Browser->>Server: Fetch vendor-react.js
    Browser->>Server: Fetch vendor-pdfjs.js
    Browser->>Server: Fetch index.js
    Browser->>Browser: Execute scripts
    Browser-->>Browser: Render UI
```

### CORS Fix with Vite Proxy

```mermaid
sequenceDiagram
    participant Browser as Browser
    participant ViteDev as Vite Dev Server
    participant Backend as Backend API
    
    Browser->>ViteDev: Fetch http://localhost:5173/api/v1/upload
    ViteDev->>ViteDev: Match /api proxy rule
    ViteDev->>Backend: Forward to http://localhost:8000/api/v1/upload
    Backend-->>ViteDev: Response (no CORS needed)
    ViteDev-->>Browser: Return response (same origin)
    
    Browser->>Browser: No CORS error! ✅
```

---

## Bundle Size Analysis

```
dist/
├── index.html (0.95 kB gzip)
├── assets/
│   ├── pdf.worker.min.mjs (1046 kB) - PDF.js worker
│   ├── vendor-react.css (9.09 kB gzip)
│   ├── vendor-react.js (215 kB gzip) - React + React-DOM
│   ├── vendor-pdfjs.js (395 kB gzip) - PDF.js library
│   ├── vendor-graph.js (38 kB gzip) - D3 + Force Graph
│   ├── vendor-misc.js (570 kB gzip) - Other dependencies
│   ├── index.js (22 kB gzip) - App code
│   └── index.css (104 kB gzip) - Global styles
└── [other assets]

Total Gzipped: ~2MB
Total Uncompressed: ~3.5MB
```

---

## Acceptance Criteria

- [x] Light and dark themes working
- [x] Theme preference persisted
- [x] All text readable in both themes (contrast >= 4.5:1)
- [x] Keyboard navigation (Tab, Enter, ESC, Arrow keys)
- [x] Focus indicators visible
- [x] ARIA labels added to interactive elements
- [x] No CORS errors in browser console
- [x] Vite proxy configured for /api, /chat, /static
- [x] VITE_API_BASE_URL environment variable working
- [x] Lazy loading for PDFViewer, ChatPanel, FigureExplorer
- [x] Code splitting working (5 chunks)
- [x] Total bundle size < 2MB gzipped
- [x] Lighthouse score >= 80
- [x] Initial page load < 3 seconds
- [x] FCP < 1.5 seconds
- [x] All tests passing

---

---

## Cross-Sprint System Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Frontend as Frontend App
    participant Backend as Backend API
    participant Storage as Session Store
    participant FAISS as FAISS Index
    participant LLM as LLM Provider
    participant Cache as Explanation Cache
    
    User->>Frontend: 1. Upload PDF
    Frontend->>Backend: POST /upload
    Backend->>Backend: Extract chunks, build FAISS
    Backend->>Storage: Create session
    Storage-->>Backend: session_id
    Backend-->>Frontend: Success + figure_count
    
    User->>Frontend: 2. Browse figures
    Frontend->>Backend: GET /figures
    Backend->>Storage: Get figures
    Storage-->>Backend: figures[]
    Backend-->>Frontend: figures[] with thumbnails
    Frontend-->>User: Display gallery
    
    User->>Frontend: 3. Click figure
    Frontend->>Frontend: Open modal
    User->>Frontend: 4. Request AI explanation
    Frontend->>Backend: POST /figure/explain
    Backend->>Cache: Check cache
    
    alt Cache Hit
        Cache-->>Backend: Cached explanation
    else Cache Miss
        Backend->>LLM: Generate explanation
        LLM-->>Backend: Raw response
        Backend->>Cache: Store in cache
    end
    
    Backend-->>Frontend: {summary, insights, ...}
    Frontend-->>User: Display explanation
    
    User->>Frontend: 5. Ask question
    Frontend->>Backend: POST /chat
    Backend->>FAISS: Retrieve chunks
    FAISS-->>Backend: Top-5 chunks
    Backend->>LLM: Generate answer with context
    LLM-->>Backend: Answer
    Backend-->>Frontend: {answer, chunks_used}
    Frontend-->>User: Display answer
```

---

## Cross-Sprint Class Diagram (Full System)

```mermaid
classDiagram
    %% Frontend Classes
    class App {
        -uploadedFile: File
        -sessionId: str
        -figures: array
        -theme: str
        +handleUpload()
        +handleReset()
        +render()
    }
    
    class PDFViewer {
        -pdf: any
        +onTextSelect()
        +render()
    }
    
    class ChatPanel {
        -messages: array
        +sendMessage()
        +render()
    }
    
    class FigureExplorer {
        -figures: array
        -filters: object
        +handleFilter()
        +render()
    }
    
    %% Backend Classes
    class FastAPIApp {
        -routes: list
        +add_middleware()
        +include_router()
    }
    
    class SessionStore {
        -sessions: dict
        +create_session()
        +get_chunks()
        +get_index()
    }
    
    class RAGPipeline {
        -faiss_index: FAISS
        -embedder: SentenceTransformer
        +retrieve()
        +build_prompt()
    }
    
    class LLMFactory {
        +get_llm(provider: str)
    }
    
    class FigureExtractor {
        +extract_figures()
    }
    
    class FigureExplainService {
        -cache: OrderedDict
        +explain()
    }
    
    %% Relationships
    App --> ChatPanel
    App --> FigureExplorer
    App --> PDFViewer
    
    ChatPanel --> RAGPipeline
    RAGPipeline --> LLMFactory
    
    FigureExplorer --> FigureExtractor
    FigureExplorer --> FigureExplainService
    
    FastAPIApp --> SessionStore
    FastAPIApp --> RAGPipeline
    FastAPIApp --> FigureExtractor
    FastAPIApp --> FigureExplainService
    
    SessionStore --|contains| RAGPipeline
    
    style App fill:#e1f5ff
    style FastAPIApp fill:#fff3e0
    style RAGPipeline fill:#f3e5f5
    style SessionStore fill:#e8f5e9
```

---

## Implementation Timeline

```
Sprint 1: PDF Upload & Session Management (Mar 27 - Apr 2)
├─ Mar 27-28: Backend setup + upload endpoint
├─ Mar 29-30: Session store implementation
└─ Apr 1-2: Frontend integration + testing

Sprint 2: Conversational Chat System (Apr 3 - Apr 15)
├─ Apr 3-5: FAISS + RAG pipeline
├─ Apr 6-9: Multi-LLM integration + chat UI
└─ Apr 10-15: Testing + optimization

Sprint 3: Text Selection Explanation (Apr 8 - Apr 12)
├─ Apr 8-10: Explain endpoint + stateless design
└─ Apr 11-12: Frontend integration

Sprint 4: Figure Extraction & Management (Apr 13 - Apr 22)
├─ Apr 13-17: Figure extraction pipeline
├─ Apr 18-21: Gallery UI + search/filter
└─ Apr 22: Modal + controls

Sprint 5: AI-Powered Figure Explanation (Apr 16 - Apr 24)
├─ Apr 16-20: LLM integration + caching
├─ Apr 21-23: Explanation UI + modes
└─ Apr 24: Navigation + testing

Sprint 6: Frontend Optimization & Deployment (Apr 23 - Apr 26)
├─ Apr 23: Theme system + keyboard nav
├─ Apr 24-25: CORS fix + code splitting
└─ Apr 26: Performance testing + documentation
```

---

## Document Sign-Off

**Prepared by**: Development Team  
**Date**: April 26, 2026  
**Development Period**: March 27 - April 26, 2026 (31 Days)  
**Version**: 1.0  
**Status**: Ready for Review and Project Submission

This document defines all sprint details, sequence diagrams, and class diagrams for the ArxivMind project implementation. All 6 sprints are complete and ready for deployment.

---

## Appendix: Diagram Legend

**Mermaid Diagram Types Used**:
- **Sequence Diagrams**: Show interaction flow between components
- **Class Diagrams**: Show object-oriented structure and relationships
- **Graph/Flowchart**: Show data flow and architectural pipelines
- **Timeline**: Show sprint schedule

**Color Coding**:
- 🔵 Blue (#e1f5ff): Frontend/Input
- 🟠 Orange (#fff3e0): Processing/Backend
- 🟣 Purple (#f3e5f5): External Services/LLM
- 🟢 Green (#e8f5e9): Storage/Output

