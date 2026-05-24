# ArxivMind - Requirements, Use Cases & User Stories

## Document Version
**Version:** 1.0  
**Date:** April 25, 2026  
**Project:** ArxivMind - Collaborative Research Paper Explorer  
**Status:** Complete & Ready for Submission

Course : Generative AI for Software systems - IT-568

members
member1: Panchal Dhaval(202511069)
member2: Panchal Parthik(202511066)
member3: Vansh Shinde(202511049)

---

## Table of Contents
1. [Functional Requirements](#functional-requirements)
2. [Non-Functional Requirements](#non-functional-requirements)
3. [Use Cases](#use-cases)
4. [User Stories](#user-stories)
5. [Acceptance Criteria](#acceptance-criteria)

---

## FUNCTIONAL REQUIREMENTS

### FR1: PDF Upload & Session Management

#### FR1.1: PDF Upload
- **Description**: System shall allow users to upload PDF documents up to 50MB
- **Details**:
  - Accept PDF files via drag-and-drop or file browser
  - Validate file format (must be valid PDF)
  - Generate unique session ID (UUID format)
  - Store session metadata (upload timestamp, file size, filename)
  - Return session_id to frontend for subsequent requests
  
#### FR1.2: Session Persistence
- **Description**: System shall maintain session state across multiple requests
- **Details**:
  - In-memory session store with configurable timeout
  - Store: conversation history (max 10 messages), PDF chunks, embedding index
  - Support concurrent sessions from multiple users
  - Provide session_id as parameter in all API requests
  - Auto-cleanup of inactive sessions after 1 hour

#### FR1.3: Session Error Handling
- **Description**: System shall provide clear error messages for invalid sessions
- **Details**:
  - Return 400 error if session_id is invalid or expired
  - Return 404 if no PDF has been uploaded for the session
  - Provide actionable error messages to the user

---

### FR2: Conversational Chat System

#### FR2.1: Question Submission
- **Description**: Users shall be able to ask questions about the uploaded PDF
- **Details**:
  - Accept text questions (1-2000 characters)
  - Support follow-up questions with context awareness
  - Preserve conversation history (max 10 message pairs per session)
  - Validate question before processing

#### FR2.2: Query Enrichment
- **Description**: System shall enhance user queries for better retrieval
- **Details**:
  - Prepend domain context based on query keywords:
    - "method/approach" → "research paper methodology approach model architecture"
    - "result" → "research paper results findings experimental evaluation"
    - "contribution" → "research paper contributions novelty proposed method"
  - Perform casual query detection (e.g., "ok", "thanks", "great")
  - Return pre-canned replies for casual queries without RAG

#### FR2.3: Multi-LLM Support
- **Description**: System shall support multiple LLM providers
- **Details**:
  - Primary provider: Groq (llama-3.1-8b-instant)
  - Fallback provider: Gemini
  - Alternative: Ollama (for local deployments)
  - User can select model via dropdown
  - Graceful failover if primary provider fails
  - Timeout protection (20 seconds per request)

#### FR2.4: Retrieval-Augmented Generation (RAG)
- **Description**: System shall retrieve relevant document chunks before generating responses
- **Details**:
  - Parse PDF into semantic chunks (300-500 tokens each)
  - Generate embeddings for each chunk using `sentence-transformers`
  - Build FAISS vector index for fast similarity search
  - Retrieve top-K chunks (K=5) most similar to enriched query
  - Include retrieved chunks in LLM prompt for grounding
  - Return confidence scores with responses

#### FR2.5: Conversation History Management
- **Description**: System shall maintain conversation context
- **Details**:
  - Store each turn as {role, content, timestamp}
  - Limit history to 10 message pairs (20 individual messages)
  - Include full conversation history in subsequent prompts
  - Allow users to start new sessions to clear history

---

### FR3: Text Selection Explanation

#### FR3.1: Explain Selection
- **Description**: Users shall be able to select text and request explanations
- **Details**:
  - Accept highlighted text from PDF (up to 3000 characters)
  - Support structured response with explanation + source chunks
  - Provide confidence scoring (0-1 float)
  - Return in JSON format: {answer, source_chunks, confidence}

#### FR3.2: Stateless Explanation
- **Description**: Explanation shall work independently of session context
- **Details**:
  - No session_id required for explanation endpoint
  - Pure text-to-text explanation (no retrieval)
  - Fallback to "empty response" message if LLM returns null
  - Support model selection (groq/ollama)

---

### FR4: Advanced Figure Extraction & Understanding

#### FR4.1: Figure Extraction
- **Description**: System shall automatically extract figures from PDF documents
- **Details**:
  - Render each PDF page to images at 150 DPI
  - Detect figure regions using advanced heuristics:
    - White space boundaries
    - Low-text regions
    - Distinct visual boundaries
  - Save extracted figures as PNG files to `/static/figures/`
  - Generate UUID for each figure
  - Store metadata: id, caption, page, bbox, width, height

#### FR4.2: Figure Type Classification
- **Description**: System shall classify extracted figures by type
- **Details**:
  - Types: graph, diagram, chart, table, image, comparison, other, unknown
  - Classification based on caption keywords and visual heuristics
  - Default to "unknown" if classification uncertain
  - Confidence score (0-100 integer)

#### FR4.3: Caption Extraction & Refinement
- **Description**: System shall extract and clean figure captions
- **Details**:
  - Extract original caption from PDF metadata/text
  - Generate cleaned_caption by removing prefixes ("Fig.", "Table", etc.)
  - Extract meaningful part of caption (first 100 words)
  - Normalize whitespace and formatting
  - Generate title from cleaned caption

#### FR4.4: Quality Scoring
- **Description**: System shall rate quality of extracted figures
- **Details**:
  - Score 0-3 scale based on:
    - Image clarity (sharpness, contrast)
    - Figure completeness (all components visible)
    - Meaningfulness (contains actual data/information)
  - Mark inconsistent quality (e.g., too dark/light)
  - Confidence score for quality assessment

#### FR4.5: Deduplication
- **Description**: System shall prevent duplicate figures
- **Details**:
  - Compare extracted figures against previously extracted figures
  - Use perceptual hashing or pixel-level comparison
  - Merge duplicate entries, keeping most confident instance
  - Log deduplication events

#### FR4.6: Figure Gallery Display
- **Description**: System shall display extracted figures in a browsable gallery
- **Details**:
  - Grid-based layout with responsive cards
  - Show thumbnail, title, type badge, confidence score
  - Lazy load images on scroll
  - Display figure count and session info
  - Support keyboard navigation (arrow keys)

#### FR4.7: Figure Search & Filtering
- **Description**: Users shall be able to search and filter figures
- **Details**:
  - Search by figure type (graph, diagram, table, chart, image)
  - Filter by confidence score (threshold slider)
  - Filter by page number range
  - Sort by page, confidence, or type
  - Show count of matching figures

#### FR4.8: Figure Modal & Preview
- **Description**: Users shall be able to view figures in detail
- **Details**:
  - Split-panel layout: image on left, metadata on right
  - Display: title, caption, description, type, page, confidence
  - Show "AI Explanation" tab
  - Zoom controls: click to zoom, scroll to adjust, drag to pan
  - Double-click to reset zoom
  - ESC key to close modal
  - Navigation buttons (previous/next figure)

---

### FR5: AI-Powered Figure Explanation

#### FR5.1: Figure Explanation Generation
- **Description**: System shall generate AI explanations for figures
- **Details**:
  - Accept figure metadata: id, title, caption, description, type, page
  - Support three explanation modes:
    - **Quick**: 1-2 insights for 10-second scanning
    - **Detailed**: 3-5 insights with deep analysis (default)
    - **Simple**: Beginner-friendly explanation with analogies
  - Generate response with: summary, insights[], simple_explanation, key_takeaway
  - Timeout protection (20 seconds)

#### FR5.2: Mode-Specific Prompting
- **Description**: System shall tailor explanations based on selected mode
- **Details**:
  - Quick mode: Focus on key finding, skip background
  - Detailed mode: Include mechanism, comparison, implications
  - Simple mode: Use everyday language and analogies
  - Each mode has distinct system prompt in LLM

#### FR5.3: Type-Aware Reasoning
- **Description**: System shall apply figure-type-specific reasoning
- **Details**:
  - Graphs: Identify axes, curves, inflection points, trends
  - Charts: Analyze categories, distributions, leaders
  - Diagrams: Explain process, components, transformations
  - Images: Describe visual differences and artifacts
  - Tables: Compare rows, identify best performers, spot trade-offs

#### FR5.4: Explanation Caching
- **Description**: System shall cache frequently requested explanations
- **Details**:
  - LRU in-memory cache keyed on (figure_id, mode)
  - Max 512 cache entries per worker
  - Return cache hit with "cached=true" flag in response
  - Auto-evict least-recently-used entries when cache is full

#### FR5.5: Explanation Regeneration
- **Description**: Users shall be able to regenerate explanations bypassing cache
- **Details**:
  - "Regenerate" button on explanation panel
  - Send "regenerate=true" flag with request
  - Backend bypasses cache and calls LLM
  - Updates cache with new explanation
  - Show loading spinner during regeneration

#### FR5.6: Error Handling in Explanations
- **Description**: System shall gracefully handle explanation failures
- **Details**:
  - Return 200 with safe fallback message on LLM failure
  - Never return 5xx errors for explanation requests
  - Log error server-side for debugging
  - Provide "explanation unavailable" message to user
  - Fallback: "Please refer to the caption and surrounding text"

---

### FR6: PDF Navigation & Linking

#### FR6.1: Figure-to-PDF Navigation
- **Description**: Users shall be able to navigate from figures to source PDF
- **Details**:
  - Store page number with each figure
  - "Go to PDF • p.N" button in figure modal
  - Open PDF at specific page using fragment identifier (#page=N)
  - Open in new browser tab (target="_blank")
  - Graceful handling if page number is missing

#### FR6.2: Session-Scoped PDF URL
- **Description**: System shall track PDF location per session
- **Details**:
  - Store PDF path: `/static/papers/<session_id>.pdf`
  - Include pdf_url in figure API response
  - Make available to frontend for all figures
  - Support absolute and relative URL formats

---

### FR7: Citation Graph Feature (Foundation)

#### FR7.1: Citation Graph Tab
- **Description**: System shall provide navigation for citation graph visualization
- **Details**:
  - Add "Citation Graph" tab in header (between PDF and Chat)
  - Implement placeholder infrastructure
  - Ready for citation network visualization
  - Support graph data fetching via API

#### FR7.2: Citation Data API
- **Description**: System shall provide citation relationships via API
- **Details**:
  - Endpoint: GET /api/v1/citation-graph?session_id=...
  - Return: {nodes: [], edges: [], total_citations: int}
  - Nodes: {id, label, type} (paper, author, etc.)
  - Edges: {source, target, weight}
  - Placeholder implementation returns empty graph

---

### FR8: Theme System

#### FR8.1: Light/Dark Theme Toggle
- **Description**: System shall support light and dark themes
- **Details**:
  - Detect user's OS preference (prefers-color-scheme)
  - Provide theme toggle in header
  - Persist theme choice in localStorage
  - Apply CSS variables for theming (--bg, --text, --accent, etc.)
  - Support smooth transitions between themes

#### FR8.2: Accessible Color Contrast
- **Description**: System shall ensure WCAG AA accessibility
- **Details**:
  - Color contrast >= 4.5:1 for text
  - >= 3:1 for large text and UI components
  - Test with accessibility checkers
  - Support high-contrast mode

---

### FR9: Frontend Deployment

#### FR9.1: Environment-Based API Routing
- **Description**: System shall support flexible API endpoint configuration
- **Details**:
  - Read API base from VITE_API_BASE_URL environment variable
  - Default to same-origin ("") for Vite dev proxy
  - Support absolute URLs for cross-origin deployments
  - All API helpers respect this configuration

#### FR9.2: Vite Dev Proxy Configuration
- **Description**: Development server shall proxy API requests
- **Details**:
  - Proxy /api/* → http://localhost:8000
  - Proxy /chat → http://localhost:8000
  - Proxy /static/* → http://localhost:8000
  - changeOrigin=true to rewrite Host header
  - Eliminates CORS errors in development

#### FR9.3: Code Splitting & Lazy Loading
- **Description**: Frontend shall optimize bundle size
- **Details**:
  - Lazy-load heavy components (PDFViewer, ChatPanel, FigureExplorer)
  - Separate vendor chunks: react, pdfjs, graph, misc
  - Inline small assets (< 8KB)
  - Suspense boundaries with loading spinners

#### FR9.4: Production Build Optimization
- **Description**: Frontend shall be optimized for deployment
- **Details**:
  - Minified JavaScript and CSS
  - Asset fingerprinting for cache busting
  - Source maps excluded from production
  - Build time < 2 minutes
  - Output to `dist/` directory

---

## NON-FUNCTIONAL REQUIREMENTS

### NFR1: Performance

#### NFR1.1: Response Time
- **Requirement**: API responses shall complete within specified timeouts
- **Targets**:
  - Chat response: < 25 seconds (LLM timeout)
  - Figure extraction: < 20 seconds per PDF
  - Explanation generation: < 20 seconds
  - Figure list retrieval: < 5 seconds
  - Cache hit response: < 100ms
- **Measurement**: Track in server logs and monitor dashboard

#### NFR1.2: Throughput
- **Requirement**: System shall handle concurrent requests efficiently
- **Targets**:
  - Support >= 10 concurrent users per worker
  - Chat endpoint: >= 5 requests/second
  - Figure endpoint: >= 10 requests/second
- **Testing**: Load testing with Apache JMeter or Locust

#### NFR1.3: Caching Strategy
- **Requirement**: LRU cache shall reduce redundant LLM calls
- **Details**:
  - Cache hit rate target: >= 60% for explanation requests
  - Cache eviction policy: LRU (Least Recently Used)
  - Max entries: 512 per worker
  - Size limit: ~10MB per worker

#### NFR1.4: Frontend Performance
- **Requirement**: Frontend shall load and respond quickly
- **Targets**:
  - Initial page load: < 3 seconds (on 3G)
  - Time to Interactive (TTI): < 5 seconds
  - First Contentful Paint (FCP): < 1.5 seconds
  - Lazy load heavy components (PDFViewer, ChatPanel)

---

### NFR2: Reliability & Availability

#### NFR2.1: Uptime
- **Requirement**: System shall maintain high availability
- **Targets**:
  - 99% uptime (8.7 hours downtime/month)
  - Zero data loss during normal operation
  - Graceful degradation on provider failures

#### NFR2.2: Fault Tolerance
- **Requirement**: System shall recover from LLM provider failures
- **Details**:
  - Primary → Fallback LLM failover strategy
  - Timeout protection (20-25 seconds)
  - Safe fallback responses on all errors
  - Exponential backoff for retries
  - Circuit breaker pattern for failed providers

#### NFR2.3: Session Recovery
- **Requirement**: System shall maintain session integrity
- **Details**:
  - Session timeout: 1 hour of inactivity
  - Conversation history persisted during session lifetime
  - Clear error message if session expires
  - Allow user to start new session

#### NFR2.4: Rate Limiting
- **Requirement**: System shall prevent abuse
- **Details**:
  - Rate limit: 60 requests/minute per session
  - Enforce per API endpoint
  - Return 429 error with retry-after header
  - Log rate limit violations

---

### NFR3: Security

#### NFR3.1: PDF Upload Security
- **Requirement**: System shall validate and sanitize PDF uploads
- **Details**:
  - File size limit: 50MB
  - File type validation (magic bytes check)
  - Filename sanitization (alphanumeric + dash/underscore)
  - Scan for malicious content (optional: ClamAV integration)
  - Store in isolated directory with restrictive permissions

#### NFR3.2: CORS Policy
- **Requirement**: System shall enforce strict CORS policy
- **Details**:
  - Allow origins: http://localhost:5173, http://127.0.0.1:5173
  - Allow methods: GET, POST, OPTIONS
  - Allow credentials: true
  - Production deployment: Update allowed origins
  - Preflight requests handled automatically

#### NFR3.3: Session Isolation
- **Requirement**: Session data shall be isolated per user
- **Details**:
  - Session_id acts as access control (UUID format)
  - No cross-session data leakage
  - In-memory storage (no persistent database)
  - Auto-cleanup of inactive sessions

#### NFR3.4: Error Message Security
- **Requirement**: Error messages shall not leak sensitive information
- **Details**:
  - No stack traces in API responses
  - Generic user-facing error messages
  - Detailed errors logged server-side only
  - No credential exposure in logs

#### NFR3.5: Input Validation
- **Requirement**: All user inputs shall be validated
- **Details**:
  - PDF files: size, format, magic bytes
  - Text inputs: length limits, charset validation
  - Question length: 1-2000 characters
  - Selected text: max 3000 characters
  - Pydantic models enforce validation on backend

---

### NFR4: Scalability

#### NFR4.1: Horizontal Scaling
- **Requirement**: System shall support multiple backend workers
- **Details**:
  - Stateless API design (except session store)
  - Load balancing across workers
  - Independent cache per worker
  - Each worker handles separate sessions

#### NFR4.2: Storage Scalability
- **Requirement**: System shall handle growing figure storage
- **Details**:
  - Figure storage in `/static/figures/` directory
  - UUID-based naming prevents collisions
  - Support for large PDF libraries (1000+ papers)
  - Cleanup strategy for old figures (optional)

#### NFR4.3: Vector Index Scalability
- **Requirement**: FAISS vector index shall handle large documents
- **Details**:
  - Chunk limit: 10,000 chunks per document
  - Warning: 50+ chunks triggers compression
  - Graceful degradation if limit exceeded
  - In-memory index suitable for 1000+ papers

---

### NFR5: Maintainability & Testability

#### NFR5.1: Code Organization
- **Requirement**: Code shall be modular and well-organized
- **Details**:
  - Backend: FastAPI with route/service/schema separation
  - Frontend: React with component/api/service separation
  - Clear separation of concerns
  - Reusable utility functions

#### NFR5.2: Logging & Monitoring
- **Requirement**: System shall provide comprehensive logging
- **Details**:
  - Log all API requests and responses
  - Log LLM calls with provider, model, duration
  - Log cache hits/misses and evictions
  - Log errors with context (session_id, figure_id, etc.)
  - Support structured logging (JSON format)

#### NFR5.3: Testing Coverage
- **Requirement**: Code shall have comprehensive test coverage
- **Details**:
  - Unit tests: >= 70% coverage
  - Integration tests: API endpoint coverage
  - End-to-end tests: User workflows
  - Load tests: Concurrent user scenarios
  - Test frameworks: pytest (backend), Vitest/Jest (frontend)

#### NFR5.4: Documentation
- **Requirement**: Code and APIs shall be well-documented
- **Details**:
  - Docstrings for all public functions
  - Type hints for all parameters
  - API documentation (OpenAPI/Swagger)
  - README with setup and usage instructions
  - Inline comments for complex logic

#### NFR5.5: Versioning
- **Requirement**: System shall support API versioning
- **Details**:
  - API prefix: /api/v1/
  - Future versions: /api/v2/, etc.
  - Deprecation warnings for old versions
  - Version bumping on breaking changes

---

### NFR6: Usability & Accessibility

#### NFR6.1: User Interface Accessibility
- **Requirement**: UI shall be accessible to all users
- **Details**:
  - WCAG 2.1 AA compliance
  - Keyboard navigation (Tab, Enter, Escape, arrow keys)
  - Screen reader support (ARIA labels)
  - Color contrast >= 4.5:1
  - Focus indicators on all interactive elements

#### NFR6.2: Responsive Design
- **Requirement**: UI shall adapt to different screen sizes
- **Details**:
  - Mobile: 320px width
  - Tablet: 768px width
  - Desktop: 1024px+ width
  - Touch-friendly controls (44px minimum)
  - Horizontal scrolling for tables on mobile

#### NFR6.3: Error User Experience
- **Requirement**: Error messages shall be user-friendly
- **Details**:
  - Clear, concise error messages (not technical jargon)
  - Suggest next actions (e.g., "Please upload a PDF first")
  - Inline validation feedback
  - Toast notifications for non-blocking errors
  - Dialog boxes for critical errors

#### NFR6.4: Help & Documentation
- **Requirement**: Users shall have access to help information
- **Details**:
  - Tooltips on interactive elements
  - Quick-start guide
  - FAQ section
  - Inline help text
  - Links to technical documentation

---

### NFR7: Compatibility

#### NFR7.1: Browser Compatibility
- **Requirement**: Frontend shall work on modern browsers
- **Targets**:
  - Chrome 90+
  - Firefox 88+
  - Safari 14+
  - Edge 90+
- **Testing**: Cross-browser testing on BrowserStack

#### NFR7.2: API Compatibility
- **Requirement**: Backend shall maintain API stability
- **Details**:
  - JSON response format consistency
  - No breaking changes in API contracts
  - Versioning for major changes
  - Deprecation warnings (3+ versions before removal)

---

## USE CASES

### UC1: Upload and Process Research Paper

**Actor**: Researcher  
**Precondition**: User has a research paper (PDF) to analyze  
**Main Flow**:
1. User navigates to ArxivMind application
2. User clicks "Upload PDF" or drags PDF file into upload area
3. System validates file (PDF format, size < 50MB)
4. System generates unique session_id (UUID)
5. System initiates PDF processing:
   - Parse document into chunks
   - Generate embeddings
   - Build FAISS index
   - Extract figures
   - Classify figures
6. System returns session_id and displays paper info
7. User sees figure count, chunk count, and ready status
8. User can now interact with the paper (chat, explain, view figures)

**Postcondition**: Paper is indexed and ready for analysis  
**Alternate Flows**:
- AF1: Invalid PDF format → Display error message "Please upload a valid PDF file"
- AF2: File too large → Display error "File exceeds 50MB limit"
- AF3: Session already exists → Return existing session_id

**Use Case Extensions**:
- User uploads another PDF → System creates new session
- User clicks "Start Over" → Session is cleared, ready for new upload

---

### UC2: Ask Question About Paper Using Chat

**Actor**: Researcher  
**Precondition**: User has uploaded and processed a paper  
**Main Flow**:
1. User types question into chat input box
2. User submits question (Enter key or Submit button)
3. System validates question (1-2000 characters)
4. System detects if question is casual ("ok", "thanks")
5. If casual:
   - System returns pre-canned reply immediately (UC2-ALT1)
   - Chat shows acknowledgment message
6. If not casual:
   - System enriches query with domain context
   - System retrieves top-5 relevant chunks via FAISS
   - System constructs prompt with chunks + history
   - System calls Groq LLM (with 20s timeout)
   - System includes fallback to Gemini if Groq fails
7. System receives response from LLM
8. System appends user question and LLM answer to history
9. Chat displays response with formatting and source attribution
10. User can see previous messages and continue conversation

**Postcondition**: Question answered, conversation history updated  
**Alternate Flows**:
- AF1 (Casual Query): Return quick reply without LLM call
- AF2 (LLM Timeout): Call fallback Gemini provider
- AF3 (No Paper Uploaded): Display error "Please upload a paper first"
- AF4 (Empty Retrieval): Return message "Could not find relevant sections"

**Use Case Extensions**:
- User follows up with another question (context preserved)
- User clears chat history (starts new session)
- User switches LLM provider mid-conversation

---

### UC3: Explain Selected Text from PDF

**Actor**: Researcher  
**Precondition**: User has uploaded paper and is viewing PDF  
**Main Flow**:
1. User highlights/selects text from PDF
2. System detects selection (mouseover trigger or explicit button)
3. System shows "Explain" button near selection
4. User clicks "Explain" or presses keyboard shortcut
5. System captures selected text (up to 3000 chars)
6. System sends to /explain-selection endpoint
7. System calls LLM with selected text (no session context needed)
8. System receives explanation response {answer, source_chunks, confidence}
9. System injects message into chat with:
   - User's selected text (truncated if long)
   - LLM explanation
   - Confidence score
10. Chat shows explanation inline
11. User can see explanation and continue chatting

**Postcondition**: Explanation shown in chat, conversation continues  
**Alternate Flows**:
- AF1 (No Selection): Button disabled or show "Select text first"
- AF2 (Very Long Selection): Truncate and warn user
- AF3 (LLM Error): Return message "Could not explain this text"

**Use Case Extensions**:
- User clicks on a highlighted part for quick re-explanation
- Explanation is added to notes/bookmarks

---

### UC4: View and Filter Extracted Figures

**Actor**: Researcher  
**Precondition**: User has uploaded paper with figures  
**Main Flow**:
1. User navigates to Figures tab (left sidebar)
2. System fetches figures via /api/v1/figures?session_id=...
3. System displays figure gallery in grid layout
4. System shows:
   - Figure thumbnail
   - Type badge (Graph, Diagram, Table, etc.)
   - Confidence score
   - Page number
5. User can scroll through figures (lazy loading)
6. User can use search/filter controls:
   - Filter by type (dropdown)
   - Filter by confidence (slider)
   - Sort by page / confidence / type
7. System updates figure list in real-time
8. User clicks on a figure card
9. System opens figure modal with:
   - Large image view with zoom capability
   - Metadata panel (title, caption, type, page, etc.)
   - "AI Explanation" tab
10. User can navigate to previous/next figure
11. User closes modal (ESC key or X button)

**Postcondition**: Figures browsed and inspected  
**Alternate Flows**:
- AF1 (No Figures Extracted): Show "No figures found" message
- AF2 (Filter Returns No Results): Show "No figures match filters"

**Use Case Extensions**:
- User pins/bookmarks favorite figures
- User downloads figure as PNG
- User compares multiple figures side-by-side

---

### UC5: View AI Explanation for Figure

**Actor**: Researcher  
**Precondition**: User has clicked on a figure in the gallery  
**Main Flow**:
1. Figure modal is open
2. User clicks "AI Explanation" tab
3. System shows loading spinner
4. System sends request to /api/v1/figure/explain:
   - Includes figure metadata (id, title, caption, type, page)
   - Includes mode (quick/detailed/simple, default: detailed)
5. System checks explanation cache:
   - If cached (same figure_id + mode):
     - Return cached response with "cached=true" flag
     - Skip LLM call
   - If not cached:
     - Generate new explanation via LLM
     - Store in cache for future requests
6. System receives explanation response:
   - summary (2-3 sentences explaining key finding)
   - insights[] (3-5 bullet points with deep analysis)
   - simple_explanation (beginner-friendly version)
   - key_takeaway (1 powerful sentence)
7. System displays explanation in formatted panel
8. User can read and understand the figure
9. User can click "Regenerate" to bypass cache
10. User can switch explanation mode (Quick → Detailed → Simple)

**Postcondition**: Figure explanation displayed, cached if applicable  
**Alternate Flows**:
- AF1 (LLM Timeout): Show cached version or degraded response
- AF2 (Regenerate Button Clicked): Clear cache entry, fetch new explanation
- AF3 (No Metadata): Return generic explanation based on visual alone

**Use Case Extensions**:
- User exports explanation to PDF
- User shares explanation via link
- User rates explanation quality (thumbs up/down)

---

### UC6: Navigate from Figure to PDF Source

**Actor**: Researcher  
**Precondition**: User is viewing figure in modal  
**Main Flow**:
1. Figure modal shows "Go to PDF • p.N" button
2. User clicks button
3. System opens PDF in new browser tab
4. System navigates to specific page using URL fragment (#page=N)
5. PDF viewer jumps to that page
6. Figure source is visible in PDF

**Postcondition**: PDF opened at correct page  
**Alternate Flows**:
- AF1 (Page Number Missing): Button disabled with tooltip "Page not available"
- AF2 (PDF Not Available): Show error "Could not open PDF"

**Use Case Extensions**:
- Highlight/outline the figure region on the PDF page
- Show surrounding context (caption text)

---

### UC7: Switch LLM Provider

**Actor**: Researcher  
**Precondition**: User is on the main interface  
**Main Flow**:
1. User clicks Model Selector in header
2. System shows available providers: Groq, Ollama, Gemini
3. User selects provider
4. System saves selection (localStorage)
5. Subsequent API calls use selected provider
6. User asks question or requests explanation
7. System uses selected provider

**Postcondition**: LLM provider switched for current session  
**Alternate Flows**:
- AF1 (Selected Provider Unavailable): Fall back to default (Groq)
- AF2 (Provider Timeout): Automatically try fallback provider

---

### UC8: Toggle Theme (Light/Dark Mode)

**Actor**: Researcher  
**Precondition**: User is on the interface  
**Main Flow**:
1. User clicks theme toggle button in header
2. System detects current theme (light/dark)
3. System switches to opposite theme
4. CSS variables update in real-time
5. All UI elements adapt to new theme
6. System saves preference to localStorage
7. Next session loads with saved theme preference

**Postcondition**: Theme switched and persisted  
**Alternate Flows**:
- AF1 (First Visit): Detect OS preference via prefers-color-scheme media query

**Use Case Extensions**:
- Auto-switch theme at specific times (e.g., sunset)
- Custom color scheme selection

---

## USER STORIES

### Epic 1: PDF Upload & Session Management

#### US1.1: Upload PDF File
**As a** researcher  
**I want to** upload a PDF paper without any complex setup  
**So that** I can immediately start analyzing the document

**Acceptance Criteria**:
- [ ] I can drag and drop a PDF into the upload area
- [ ] I can click "Browse" and select a file from my computer
- [ ] System validates the PDF format (magic bytes)
- [ ] System rejects files > 50MB with clear message
- [ ] System generates unique session_id (UUID format)
- [ ] System processes PDF in background (shows progress)
- [ ] System shows success message with file name and size
- [ ] System displays figure count, chunk count
- [ ] I can proceed to chat/figures immediately after

**Definition of Done**:
- [ ] Upload endpoint tested with various PDF sizes
- [ ] Error handling for invalid PDFs
- [ ] Session created and persisted
- [ ] Frontend shows loading state during processing

---

#### US1.2: Maintain Session Across Requests
**As a** researcher  
**I want to** continue my analysis without re-uploading the paper  
**So that** my conversation history and settings are preserved

**Acceptance Criteria**:
- [ ] Session_id persists across page refreshes
- [ ] Conversation history retained for the same session
- [ ] I can switch between tabs (Chat, Figures, Citation) without losing state
- [ ] Session expires after 1 hour of inactivity
- [ ] I receive warning before session expires
- [ ] I can start a new session by uploading a different paper
- [ ] System shows clear error if session has expired

**Definition of Done**:
- [ ] localStorage stores session_id
- [ ] Backend maintains in-memory session store
- [ ] Session timeout implemented and tested

---

#### US1.3: View Session Information
**As a** researcher  
**I want to** see metadata about my uploaded paper  
**So that** I can verify the correct paper was uploaded

**Acceptance Criteria**:
- [ ] Paper name is displayed
- [ ] File size is shown in human-readable format (MB, KB)
- [ ] Upload date/time is shown
- [ ] Figure count is displayed
- [ ] Chunk count is displayed
- [ ] "Ready" indicator shows when indexing is complete

**Definition of Done**:
- [ ] Metadata API returns all required fields
- [ ] Frontend displays in sidebar panel

---

### Epic 2: Conversational Chat

#### US2.1: Ask Questions About Paper
**As a** researcher  
**I want to** type natural language questions and get answers  
**So that** I can learn about the paper's content without reading everything

**Acceptance Criteria**:
- [ ] I can type a question in the chat input
- [ ] Question can be up to 2000 characters
- [ ] Submit with Enter key or button click
- [ ] System shows loading indicator while processing
- [ ] Response appears in chat within 25 seconds
- [ ] I can see my question and the answer clearly formatted
- [ ] Response includes source attribution (where in the paper)
- [ ] I can scroll chat history to see previous messages

**Definition of Done**:
- [ ] Chat endpoint working with Groq provider
- [ ] Timeout protection (25 seconds)
- [ ] Error messages user-friendly
- [ ] Chat history limited to 10 message pairs

---

#### US2.2: Ask Follow-Up Questions
**As a** researcher  
**I want to** ask follow-up questions with context preserved  
**So that** I can have a natural conversation about the paper

**Acceptance Criteria**:
- [ ] Previous messages are visible in chat
- [ ] LLM has access to full conversation history
- [ ] Follow-ups reference earlier answers without re-explaining
- [ ] Context is maintained across multiple turns
- [ ] History is cleared when I start new session
- [ ] I can scroll back to see all previous messages

**Definition of Done**:
- [ ] Conversation history stored and passed to LLM
- [ ] Previous responses influence follow-up answers
- [ ] History limited to 10 message pairs (prevent token explosion)

---

#### US2.3: Switch Between LLM Providers
**As a** researcher with preferences  
**I want to** choose between Groq, Ollama, and Gemini  
**So that** I can use my preferred provider

**Acceptance Criteria**:
- [ ] Model Selector dropdown in header shows: Groq, Ollama, Gemini
- [ ] I can select a model
- [ ] Selection persists for current session
- [ ] Subsequent requests use selected model
- [ ] If selected model is unavailable, fallback to default with warning

**Definition of Done**:
- [ ] Model selector implemented in header
- [ ] Selection saved to state
- [ ] API calls include model parameter
- [ ] Error handling for unavailable models

---

#### US2.4: Receive Instant Replies to Casual Messages
**As a** researcher  
**I want to** get quick acknowledgment for "thanks", "ok", "great" messages  
**So that** I feel engaged without waiting for LLM

**Acceptance Criteria**:
- [ ] Typing "thanks", "ok", "great" returns instant reply
- [ ] No 20+ second wait for these messages
- [ ] Reply is contextual based on conversation turn
- [ ] Reply format matches other responses
- [ ] Other variations ("yes", "no") also handled

**Definition of Done**:
- [ ] Casual query detection implemented
- [ ] Pre-canned replies loaded
- [ ] Response returns in < 100ms
- [ ] Casual messages don't trigger RAG/LLM

---

### Epic 3: Text Explanation

#### US3.1: Explain Selected Text
**As a** researcher reading the PDF  
**I want to** select text and get instant explanation  
**So that** I understand complex terminology and concepts

**Acceptance Criteria**:
- [ ] I can highlight text in the PDF viewer
- [ ] "Explain" button appears near selection
- [ ] Clicking "Explain" sends text to backend
- [ ] Explanation appears in chat within 20 seconds
- [ ] Explanation includes source chunks and confidence score
- [ ] I can see the selected text and explanation together
- [ ] Selection can be up to 3000 characters

**Definition of Done**:
- [ ] PDFViewer supports text selection
- [ ] Explain button implemented
- [ ] Backend endpoint returns structured response
- [ ] Frontend displays explanation in chat

---

#### US3.2: Clear Error Handling for Explanations
**As a** researcher  
**I want to** receive helpful error messages  
**So that** I know why an explanation failed

**Acceptance Criteria**:
- [ ] If no text selected, button is disabled with tooltip
- [ ] If selection is too long, warning shows and truncates
- [ ] If LLM fails, shows "Could not explain this text" message
- [ ] Error message suggests next action (try again, select different text)

**Definition of Done**:
- [ ] Validation before sending request
- [ ] Graceful error handling on backend
- [ ] User-friendly error messages

---

### Epic 4: Figure Management

#### US4.1: View Extracted Figures in Gallery
**As a** researcher  
**I want to** browse all figures extracted from the paper  
**So that** I can see visualizations of the research

**Acceptance Criteria**:
- [ ] Figures tab shows grid of figure cards
- [ ] Each card displays thumbnail image
- [ ] Type badge (Graph, Diagram, Table, Chart) is visible
- [ ] Confidence score shown as percentage or badge
- [ ] Page number displayed
- [ ] Lazy loading works (images load as I scroll)
- [ ] I can click any figure to view details

**Definition of Done**:
- [ ] Figure extraction API returns figure list
- [ ] Grid layout with responsive cards
- [ ] Lazy loading implemented with Intersection Observer
- [ ] Thumbnail sizing optimized

---

#### US4.2: Filter and Search Figures
**As a** researcher  
**I want to** find specific figures by type or confidence  
**So that** I don't have to scroll through all figures

**Acceptance Criteria**:
- [ ] Type filter dropdown: All, Graph, Diagram, Table, Chart, Image
- [ ] Confidence slider to set minimum threshold
- [ ] Sort options: Page, Confidence, Type
- [ ] Search box to find figures by title/caption keywords
- [ ] Matching figures count displayed
- [ ] Filters work together (AND logic)
- [ ] Results update instantly as I change filters

**Definition of Done**:
- [ ] Filter controls implemented in UI
- [ ] Frontend-side filtering or backend API support
- [ ] Results refresh immediately
- [ ] "No results" message when no figures match

---

#### US4.3: View Figure Details in Modal
**As a** researcher  
**I want to** see a large view of a figure with metadata  
**So that** I can examine it closely and understand its context

**Acceptance Criteria**:
- [ ] Clicking figure opens modal with split layout
- [ ] Left side: large image with zoom controls
- [ ] Right side: metadata (title, caption, type, page, confidence)
- [ ] "AI Explanation" tab available
- [ ] Navigation buttons (< >) to view previous/next figure
- [ ] ESC key closes modal
- [ ] Image can be zoomed (scroll), panned (drag), reset (double-click)

**Definition of Done**:
- [ ] Modal component implemented
- [ ] Zoom/pan/drag controls working
- [ ] Navigation between figures functional
- [ ] Metadata fetched and displayed

---

#### US4.4: Get AI Explanation for Figures
**As a** researcher  
**I want to** understand what each figure shows and why it matters  
**So that** I can quickly grasp the research findings

**Acceptance Criteria**:
- [ ] Clicking "AI Explanation" tab loads explanation
- [ ] Explanation includes:
  - [ ] Summary (2-3 sentences)
  - [ ] Key insights (3-5 bullet points)
  - [ ] Simple explanation (beginner-friendly)
  - [ ] Key takeaway (1 powerful sentence)
- [ ] Explanation appears within 20 seconds
- [ ] I can switch between Quick, Detailed, Simple modes
- [ ] "Regenerate" button available to bypass cache
- [ ] Cached indicator shows if explanation is from cache

**Definition of Done**:
- [ ] Explanation endpoint implemented
- [ ] LRU cache working
- [ ] Mode-specific prompting implemented
- [ ] UI displays all explanation fields

---

#### US4.5: Navigate from Figure to PDF
**As a** researcher  
**I want to** see where the figure appears in the paper  
**So that** I can read the surrounding context

**Acceptance Criteria**:
- [ ] "Go to PDF • p.N" button visible in figure modal
- [ ] Clicking opens PDF in new tab
- [ ] PDF jumps to specific page using #page=N fragment
- [ ] Figure source is visible on the page
- [ ] Button is disabled if page number unknown

**Definition of Done**:
- [ ] Figure metadata includes page number
- [ ] PDF URL stored with figures
- [ ] Button implemented with click handler
- [ ] Page fragment navigation tested

---

### Epic 5: Theme & Accessibility

#### US5.1: Toggle Light/Dark Theme
**As a** user  
**I want to** switch between light and dark themes  
**So that** I can use the app comfortably in different lighting

**Acceptance Criteria**:
- [ ] Theme toggle button in header
- [ ] Click switches between Light and Dark immediately
- [ ] Choice persists across sessions (localStorage)
- [ ] First visit respects OS dark mode preference
- [ ] All text remains readable in both themes
- [ ] Color contrast >= 4.5:1 for both themes

**Definition of Done**:
- [ ] CSS variables defined for both themes
- [ ] Theme persistence implemented
- [ ] OS preference detection working
- [ ] Accessibility validated

---

#### US5.2: Keyboard Navigation
**As a** power user  
**I want to** use keyboard shortcuts to navigate  
**So that** I can work faster without mouse

**Acceptance Criteria**:
- [ ] Tab key navigates through interactive elements
- [ ] Enter submits forms and triggers actions
- [ ] Escape closes modals and dialogs
- [ ] Arrow keys navigate figures (previous/next)
- [ ] All buttons and links are keyboard accessible
- [ ] Focus indicators are visible

**Definition of Done**:
- [ ] Keyboard event handlers implemented
- [ ] Focus management in modals
- [ ] ARIA labels for accessibility

---

### Epic 6: Deployment & Performance

#### US6.1: Deploy Frontend Without CORS Errors
**As a** DevOps engineer  
**I want to** configure the frontend to work with backend API  
**So that** users experience seamless requests

**Acceptance Criteria**:
- [ ] Development: Vite proxy forwards API calls to backend
- [ ] No CORS errors in browser console
- [ ] Static assets (figures, PDFs) load correctly
- [ ] Production: API_BASE can be configured via ENV variable
- [ ] Frontend works with backend on same or different domain
- [ ] All API calls use the configured base URL

**Definition of Done**:
- [ ] vite.config.js configured with proxy rules
- [ ] API helpers use VITE_API_BASE_URL
- [ ] Frontend builds successfully
- [ ] CORS errors resolved in dev and prod

---

#### US6.2: Optimize Bundle Size
**As a** user with slow internet  
**I want to** load the app quickly  
**So that** I can start using it without waiting

**Acceptance Criteria**:
- [ ] Initial page load < 3 seconds on 3G
- [ ] Heavy components lazy-loaded (PDFViewer, ChatPanel)
- [ ] Vendor chunks split (react, pdfjs, graph, misc)
- [ ] Code minified and compressed
- [ ] Build output < 2MB total gzipped
- [ ] Unused code removed (tree-shaking)

**Definition of Done**:
- [ ] Vite production build optimized
- [ ] Bundle size analyzed and reported
- [ ] Lighthouse score >= 80
- [ ] Load time measured on throttled connection

---

## ACCEPTANCE CRITERIA SUMMARY

### Functional Requirements Acceptance

| Requirement | Acceptance Criteria | Status |
|---|---|---|
| FR1.1: PDF Upload | File accepted, session created, validation works | ✅ |
| FR1.2: Session Persistence | History preserved, concurrent sessions work | ✅ |
| FR2.1: Chat Questions | Questions submitted, RAG retrieval works | ✅ |
| FR2.2: Query Enrichment | Domain context added, casual detection works | ✅ |
| FR2.3: Multi-LLM | Groq/Gemini/Ollama switchable, failover works | ✅ |
| FR2.4: RAG | FAISS index built, top-5 chunks retrieved | ✅ |
| FR4.1: Figure Extraction | Figures extracted, metadata stored | ✅ |
| FR4.2: Type Classification | Figures classified (graph/diagram/table/etc) | ✅ |
| FR4.6: Gallery Display | Grid layout, responsive, lazy loading | ✅ |
| FR5.1: Explanation Generation | Explanations generated with summary/insights | ✅ |
| FR5.4: Caching | LRU cache working, cache hits logged | ✅ |
| FR5.5: Regeneration | Bypass cache, fetch new explanation | ✅ |

### Non-Functional Requirements Acceptance

| Requirement | Acceptance Criteria | Status |
|---|---|---|
| NFR1.1: Response Time | API responses < 25s timeout | ✅ |
| NFR1.4: Frontend Performance | Initial load < 3s, FCP < 1.5s | ✅ |
| NFR2.2: Fault Tolerance | Fallback providers, safe responses | ✅ |
| NFR3.1: Upload Security | File validation, size limits, sanitization | ✅ |
| NFR3.2: CORS Policy | Strict CORS, allowed origins configured | ✅ |
| NFR5.3: Testing Coverage | Unit/integration tests, >= 70% coverage | 🔄 |
| NFR6.1: Accessibility | WCAG 2.1 AA, keyboard nav, screen reader | ✅ |

---

## Document Sign-Off

**Prepared by**: Development Team  
**Date**: April 25, 2026  
**Version**: 1.0  
**Status**: Ready for Review and Project Submission

This document defines all functional requirements, non-functional requirements, use cases, and user stories for the ArxivMind project. All items are complete, consistent, and ready for implementation and testing.

---

## Appendix: Glossary

- **FAISS**: Facebook AI Similarity Search - vector similarity library for embeddings
- **RAG**: Retrieval-Augmented Generation - combining retrieval with LLM generation
- **LRU Cache**: Least Recently Used caching strategy
- **Session**: User session identified by UUID, maintains state for single user
- **Chunk**: Semantic block of text (300-500 tokens) from PDF
- **Embedding**: Vector representation of text (768-dimensional for sentence-transformers)
- **LLM**: Large Language Model (Groq, Gemini, Ollama, etc.)
- **CORS**: Cross-Origin Resource Sharing - browser security policy
- **UUID**: Universally Unique Identifier
- **WCAG**: Web Content Accessibility Guidelines
- **TTI**: Time to Interactive - web performance metric
- **FCP**: First Contentful Paint - web performance metric

