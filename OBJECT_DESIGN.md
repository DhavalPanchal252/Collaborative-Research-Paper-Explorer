# ArxivMind - Object Design Document
## Detailed OOP Design for All Implemented Sprints

### Document Version
**Version:** 1.0  
**Date:** April 26, 2026  
**Development Period:** March 27 - April 26, 2026 (31 Days)  
**Project:** ArxivMind - AI-Powered Research Paper Analysis Platform  
**Status:** Complete & Ready for Submission

---

## Table of Contents

1. [Design Overview](#design-overview)
2. [Design Principles & Patterns](#design-principles--patterns)
3. [Backend Object Design](#backend-object-design)
4. [Frontend Object Design](#frontend-object-design)
5. [Domain Objects](#domain-objects)
6. [Factory Pattern Implementation](#factory-pattern-implementation)
7. [Service Layer Design](#service-layer-design)
8. [Error Handling & Validation](#error-handling--validation)
9. [State Management Design](#state-management-design)
10. [Object Lifecycle Management](#object-lifecycle-management)

---

## Design Overview

## Object-Oriented Design Justification

Object-oriented design was chosen to organize the system into reusable and modular components. Classes encapsulate data and behavior, making the system easier to maintain, extend, and test. Design patterns further improve flexibility and scalability.

### Design Philosophy

The ArxivMind system follows **layered architecture** with clear object responsibilities:

1. **Domain Objects** - Pure data models (PDF, Session, Figure, Message)
2. **Service Objects** - Business logic encapsulation (RAGPipeline, FigureExtractor)
3. **Repository Objects** - Data access abstraction (SessionStore, FAISSIndex)
4. **Factory Objects** - Object creation logic (LLMFactory, ComponentFactory)
5. **Component Objects** - Reusable UI building blocks (React components)

### Core Design Principles Applied

| Principle | Implementation | Benefit |
|-----------|---|---------|
| **Single Responsibility** | Each class has one reason to change | Easy to test and maintain |
| **Open/Closed** | Classes open for extension, closed for modification | LLM providers can be added without changing core |
| **Liskov Substitution** | All LLM providers implement same interface | Polymorphic failover system |
| **Interface Segregation** | Small focused interfaces | Clients depend only on methods they use |
| **Dependency Inversion** | Depend on abstractions, not concretions | LLM factory injects providers |
| **DRY (Don't Repeat Yourself)** | Common logic in base classes | Reduced code duplication |

## Object Interaction Summary

The system follows a layered interaction model:

- UI components interact with backend APIs.
- API layer invokes service objects such as RAGPipeline and FigureExtractService.
- Service objects coordinate with repository objects (SessionStore, FAISSIndex).
- Repository objects manage storage and retrieval of data.
- Factory objects (LLMFactory) provide LLM instances dynamically.
- Domain objects (Session, PDF, Chunk, Figure) carry data across layers.

This interaction ensures separation of concerns and modular design.

### Object Responsibility Table
| Object Type | Examples | Responsibility |
|------------|--------|--------------|
| Domain | PDF, Session | Data representation |
| Service | RAGPipeline | Business logic |
| Repository | FAISSIndex | Data storage |
| Factory | LLMFactory | Object creation |
| UI | React Components | User interaction |

---

## Design Patterns Used

### 1. Factory Pattern (LLMFactory)

**Purpose:** Create LLM provider instances without specifying concrete classes

```mermaid
classDiagram
    class LLMProvider {
        <<interface>>
        +call(prompt: str) str
        +get_model_name() str
        +get_timeout() int
    }
    
    class GroqLLM {
        -api_key: str
        -model_name: str
        -timeout: int
        +call(prompt: str) str
        +get_model_name() str
        +get_timeout() int
    }
    
    class GeminiLLM {
        -api_key: str
        -model_name: str
        -timeout: int
        +call(prompt: str) str
        +get_model_name() str
        +get_timeout() int
    }
    
    class OllamaLLM {
        -base_url: str
        -model_name: str
        -timeout: int
        +call(prompt: str) str
        +get_model_name() str
        +get_timeout() int
    }
    
    class LLMFactory {
        -providers: dict
        +get_llm(provider: str) LLMProvider
        +get_available_providers() list
        +failover_call(prompt: str) str
        -initialize_providers()
    }
    
    LLMProvider <|.. GroqLLM
    LLMProvider <|.. GeminiLLM
    LLMProvider <|.. OllamaLLM
    LLMFactory --> LLMProvider
```

**Implementation:**
```python
class LLMProvider:
    """Abstract base class for LLM providers"""
    def call(self, prompt: str) -> str:
        raise NotImplementedError()
    
    def get_model_name(self) -> str:
        raise NotImplementedError()
    
    def get_timeout(self) -> int:
        raise NotImplementedError()

class GroqLLM(LLMProvider):
    def __init__(self, api_key: str):
        self.client = Groq(api_key=api_key)
        self.model_name = "mixtral-8x7b-32768"
        self.timeout = 20
    
    def call(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            timeout=self.timeout
        )
        return response.choices[0].message.content

class LLMFactory:
    """Factory for creating LLM provider instances"""
    _providers = {}
    
    @classmethod
    def initialize(cls):
        cls._providers = {
            "groq": GroqLLM(api_key=os.getenv("GROQ_API_KEY")),
            "gemini": GeminiLLM(api_key=os.getenv("GEMINI_API_KEY")),
            "ollama": OllamaLLM(base_url=os.getenv("OLLAMA_URL"))
        }
    
    @classmethod
    def get_llm(cls, provider: str) -> LLMProvider:
        if provider not in cls._providers:
            raise ValueError(f"Unknown provider: {provider}")
        return cls._providers[provider]
    
    @classmethod
    def failover_call(cls, prompt: str) -> str:
        # Try Groq first (fastest)
        try:
            groq_llm = cls.get_llm("groq")
            return groq_llm.call(prompt)
        except TimeoutError:
            logger.warning("Groq timeout, trying Gemini")
        except Exception as e:
            logger.error(f"Groq failed: {e}")
        
        # Fallback to Gemini
        try:
            gemini_llm = cls.get_llm("gemini")
            return gemini_llm.call(prompt)
        except Exception as e:
            logger.error(f"Gemini failed: {e}")
            raise RuntimeError("All LLM providers failed")
```

**Advantages:**
- Easy to add new LLM providers
- Clients don't know concrete provider types
- Failover logic centralized
- Provider configuration isolated

---

### 2. Singleton Pattern (SessionStore, FAISSIndex)

**Purpose:** Ensure only one instance manages all sessions/indices

```python
class SessionStore:
    """Singleton managing all session data"""
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance.sessions = {}
                    cls._instance.lock = threading.Lock()
        return cls._instance
    
    def create_session(self, session_id: str) -> dict:
        with self.lock:
            if session_id in self.sessions:
                raise ValueError(f"Session {session_id} already exists")
            
            self.sessions[session_id] = {
                "created_at": datetime.now(),
                "chunks": [],
                "chat_history": [],
                "figures": [],
                "metadata": {}
            }
            return self.sessions[session_id]
    
    def get_session(self, session_id: str) -> dict:
        with self.lock:
            if session_id not in self.sessions:
                raise ValueError(f"Session {session_id} not found")
            self.sessions[session_id]["last_accessed"] = datetime.now()
            return self.sessions[session_id]
    
    def delete_session(self, session_id: str) -> None:
        with self.lock:
            if session_id in self.sessions:
                del self.sessions[session_id]
```

**Thread Safety:**
- `threading.Lock()` protects concurrent access
- Thread-safe singleton initialization (double-checked locking)

---

### 3. Strategy Pattern (Explanation Modes)

**Purpose:** Encapsulate different figure explanation strategies

```mermaid
classDiagram
    class ExplanationStrategy {
        <<interface>>
        +generate(figure: Figure, llm: LLMProvider) str
        +get_prompt_template() str
    }
    
    class BriefExplanation {
        +generate(figure: Figure, llm: LLMProvider) str
        +get_prompt_template() str
    }
    
    class DetailedExplanation {
        +generate(figure: Figure, llm: LLMProvider) str
        +get_prompt_template() str
    }
    
    class TechnicalExplanation {
        +generate(figure: Figure, llm: LLMProvider) str
        +get_prompt_template() str
    }
    
    class LaymanExplanation {
        +generate(figure: Figure, llm: LLMProvider) str
        +get_prompt_template() str
    }
    
    class FigureExplainService {
        -strategy: ExplanationStrategy
        -cache: ExplanationCache
        +explain(figure: Figure, mode: str) str
        -set_strategy(mode: str)
    }
    
    ExplanationStrategy <|.. BriefExplanation
    ExplanationStrategy <|.. DetailedExplanation
    ExplanationStrategy <|.. TechnicalExplanation
    ExplanationStrategy <|.. LaymanExplanation
    FigureExplainService --> ExplanationStrategy
```

**Implementation:**
```python
class ExplanationStrategy:
    """Abstract strategy for figure explanations"""
    def generate(self, figure: Figure, llm: LLMProvider) -> str:
        raise NotImplementedError()
    
    def get_prompt_template(self) -> str:
        raise NotImplementedError()

class BriefExplanation(ExplanationStrategy):
    def get_prompt_template(self) -> str:
        return """Provide a 2-3 sentence explanation of this figure:
        Title: {title}
        Caption: {caption}
        Type: {type}
        
        Brief explanation:"""
    
    def generate(self, figure: Figure, llm: LLMProvider) -> str:
        prompt = self.get_prompt_template().format(
            title=figure.title,
            caption=figure.caption,
            type=figure.type
        )
        return llm.call(prompt)

class DetailedExplanation(ExplanationStrategy):
    def get_prompt_template(self) -> str:
        return """Provide a detailed explanation of this figure (10-15 sentences):
        Title: {title}
        Caption: {caption}
        Type: {type}
        Page: {page}
        
        Detailed explanation:"""
    
    def generate(self, figure: Figure, llm: LLMProvider) -> str:
        prompt = self.get_prompt_template().format(
            title=figure.title,
            caption=figure.caption,
            type=figure.type,
            page=figure.page_number
        )
        return llm.call(prompt)

class FigureExplainService:
    """Service using explanation strategies"""
    def __init__(self, cache: ExplanationCache):
        self.cache = cache
        self.strategies = {
            "brief": BriefExplanation(),
            "detailed": DetailedExplanation(),
            "technical": TechnicalExplanation(),
            "layman": LaymanExplanation()
        }
    
    def explain(self, figure: Figure, mode: str) -> str:
        cache_key = (figure.id, mode)
        
        # Check cache first
        if self.cache.exists(cache_key):
            return self.cache.get(cache_key)
        
        # Generate using strategy
        strategy = self.strategies[mode]
        llm = LLMFactory.get_llm("groq")
        explanation = strategy.generate(figure, llm)
        
        # Store in cache
        self.cache.set(cache_key, explanation)
        return explanation
```

**Advantages:**
- Easy to add new explanation modes
- Algorithms encapsulated in strategy classes
- Runtime strategy selection
- Each strategy can vary prompt independently

---

### 4. Adapter Pattern (PDFAdapter)

**Purpose:** Adapt different PDF libraries to common interface

```python
class PDFAdapter:
    """Adapter interface for PDF operations"""
    def extract_text(self) -> str:
        raise NotImplementedError()
    
    def get_page_count(self) -> int:
        raise NotImplementedError()
    
    def render_page(self, page_num: int, dpi: int) -> Image:
        raise NotImplementedError()

class PyPDF2Adapter(PDFAdapter):
    """Adapter for PyPDF2 library"""
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.reader = PdfReader(pdf_path)
    
    def extract_text(self) -> str:
        text = ""
        for page in self.reader.pages:
            text += page.extract_text()
        return text
    
    def get_page_count(self) -> int:
        return len(self.reader.pages)
    
    def render_page(self, page_num: int, dpi: int) -> Image:
        # Use pdf2image for rendering
        images = convert_from_path(self.pdf_path, first_page=page_num, 
                                   last_page=page_num, dpi=dpi)
        return images[0]

class PDFProcessorFactory:
    """Creates appropriate PDF adapter based on file"""
    @staticmethod
    def create_adapter(pdf_path: str) -> PDFAdapter:
        # Could select different adapters based on needs
        return PyPDF2Adapter(pdf_path)
```

---

### 5. Observer Pattern (Figure Extraction Events)

**Purpose:** Notify interested parties when figures are extracted

```python
class ExtractionObserver:
    """Observer for figure extraction events"""
    def on_extraction_started(self, session_id: str) -> None:
        raise NotImplementedError()
    
    def on_figure_extracted(self, figure: Figure) -> None:
        raise NotImplementedError()
    
    def on_extraction_complete(self, session_id: str, count: int) -> None:
        raise NotImplementedError()

class FigureUIObserver(ExtractionObserver):
    """Observer that updates UI during extraction"""
    def __init__(self, websocket_connection):
        self.ws = websocket_connection
    
    def on_extraction_started(self, session_id: str) -> None:
        self.ws.send_json({"type": "extraction_started", "session_id": session_id})
    
    def on_figure_extracted(self, figure: Figure) -> None:
        self.ws.send_json({
            "type": "figure_extracted",
            "figure_id": figure.id,
            "page": figure.page_number,
            "caption": figure.caption
        })
    
    def on_extraction_complete(self, session_id: str, count: int) -> None:
        self.ws.send_json({
            "type": "extraction_complete",
            "session_id": session_id,
            "total_figures": count
        })

class FigureExtractorSubject:
    """Subject that notifies observers"""
    def __init__(self):
        self.observers = []
    
    def attach(self, observer: ExtractionObserver) -> None:
        self.observers.append(observer)
    
    def detach(self, observer: ExtractionObserver) -> None:
        self.observers.remove(observer)
    
    def notify_started(self, session_id: str) -> None:
        for observer in self.observers:
            observer.on_extraction_started(session_id)
    
    def notify_figure_extracted(self, figure: Figure) -> None:
        for observer in self.observers:
            observer.on_figure_extracted(figure)
    
    def notify_complete(self, session_id: str, count: int) -> None:
        for observer in self.observers:
            observer.on_extraction_complete(session_id, count)
```

---

## Backend Object Design

### Layer 1: Domain Objects

#### PDF Object

```mermaid
classDiagram
    class PDF {
        -filename: str
        -file_path: str
        -file_size_bytes: int
        -total_pages: int
        -md5_hash: str
        -uploaded_at: datetime
        -pages: list
        +extract_text() str
        +get_page(page_num: int) Page
        +validate() bool
    }
    
    class Page {
        -page_number: int
        -text: str
        -width: float
        -height: float
        -images: list
        +get_text() str
        +get_dimensions() tuple
    }
    
    PDF --> Page
```

**PDF Class Implementation:**
```python
class PDF:
    """Domain object representing a PDF document"""
    def __init__(self, filename: str, file_path: str):
        self.filename = filename
        self.file_path = file_path
        self.file_size_bytes = os.path.getsize(file_path)
        self.md5_hash = self._calculate_hash()
        self.uploaded_at = datetime.now()
        self.pages = []
        self.total_pages = 0
    
    def _calculate_hash(self) -> str:
        """Calculate MD5 hash for deduplication"""
        md5 = hashlib.md5()
        with open(self.file_path, 'rb') as f:
            md5.update(f.read())
        return md5.hexdigest()
    
    def validate(self) -> bool:
        """Validate PDF structure and readability"""
        try:
            reader = PdfReader(self.file_path)
            self.total_pages = len(reader.pages)
            return self.total_pages > 0
        except Exception as e:
            logger.error(f"PDF validation failed: {e}")
            return False
    
    def extract_text(self) -> str:
        """Extract all text from PDF"""
        text = ""
        reader = PdfReader(self.file_path)
        for page in reader.pages:
            text += page.extract_text()
        return text
    
    def __repr__(self) -> str:
        return f"PDF(filename={self.filename}, pages={self.total_pages})"
```

---

#### Session Object

```python
class Session:
    """Domain object representing a user session"""
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.created_at = datetime.now()
        self.last_accessed = datetime.now()
        self.pdf: Optional[PDF] = None
        self.chunks: List[Chunk] = []
        self.chat_history: List[Message] = []
        self.figures: List[Figure] = []
        self.metadata: Dict = {}
    
    def add_pdf(self, pdf: PDF) -> None:
        """Attach PDF to session"""
        self.pdf = pdf
        self.metadata["pdf_filename"] = pdf.filename
        self.metadata["total_pages"] = pdf.total_pages
    
    def add_chunk(self, chunk: Chunk) -> None:
        """Add text chunk to session"""
        self.chunks.append(chunk)
    
    def add_message(self, message: Message) -> None:
        """Add chat message to history"""
        self.chat_history.append(message)
    
    def add_figure(self, figure: Figure) -> None:
        """Add extracted figure to session"""
        self.figures.append(figure)
    
    def is_expired(self, timeout_hours: int = 24) -> bool:
        """Check if session has expired"""
        return (datetime.now() - self.last_accessed).total_seconds() > timeout_hours * 3600
    
    def touch(self) -> None:
        """Update last access time"""
        self.last_accessed = datetime.now()
    
    def get_chunk_count(self) -> int:
        return len(self.chunks)
    
    def get_figure_count(self) -> int:
        return len(self.figures)
    
    def get_message_count(self) -> int:
        return len(self.chat_history)
```

---

#### Chunk Object

```python
class Chunk:
    """Domain object representing a text chunk"""
    def __init__(self, chunk_id: str, text: str, page_number: int):
        self.chunk_id = chunk_id
        self.text = text
        self.page_number = page_number
        self.char_start = 0
        self.char_end = len(text)
        self.vector: Optional[np.ndarray] = None
        self.metadata = {
            "created_at": datetime.now(),
            "word_count": len(text.split())
        }
    
    def set_vector(self, vector: np.ndarray) -> None:
        """Set embedding vector for this chunk"""
        if len(vector) != 384:
            raise ValueError(f"Expected 384-dim vector, got {len(vector)}")
        self.vector = vector
    
    def get_similarity(self, other_vector: np.ndarray) -> float:
        """Calculate cosine similarity with another vector"""
        if self.vector is None:
            return 0.0
        return np.dot(self.vector, other_vector) / (
            np.linalg.norm(self.vector) * np.linalg.norm(other_vector)
        )
    
    def __repr__(self) -> str:
        return f"Chunk(id={self.chunk_id}, page={self.page_number}, words={self.metadata['word_count']})"
```

---

#### Message Object

```python
class Message:
    """Domain object representing a chat message"""
    def __init__(self, message_id: str, role: str, content: str):
        self.message_id = message_id
        self.role = role  # "user" or "assistant"
        self.content = content
        self.timestamp = datetime.now()
        self.model_used: Optional[str] = None
        self.source_chunks: List[str] = []
        self.generation_time_ms: Optional[int] = None
        self.tokens_used: Optional[int] = None
    
    def is_user_message(self) -> bool:
        return self.role == "user"
    
    def is_assistant_message(self) -> bool:
        return self.role == "assistant"
    
    def add_source_chunk(self, chunk_id: str) -> None:
        """Add source chunk reference"""
        self.source_chunks.append(chunk_id)
    
    def set_metadata(self, model: str, generation_time: int, tokens: int) -> None:
        """Set generation metadata"""
        self.model_used = model
        self.generation_time_ms = generation_time
        self.tokens_used = tokens
    
    def __repr__(self) -> str:
        return f"Message(id={self.message_id}, role={self.role}, len={len(self.content)})"
```

---

#### Figure Object

```python
class Figure:
    """Domain object representing an extracted figure"""
    def __init__(self, figure_id: str, page_number: int):
        self.figure_id = figure_id
        self.page_number = page_number
        self.caption = ""
        self.clean_caption = ""
        self.title = ""
        self.type = ""  # "line_plot", "bar_chart", "heatmap", etc.
        self.image_path = ""
        self.quality_score = 0  # 0-100
        self.confidence = 0.0  # 0-1
        self.dimensions = {"width": 0, "height": 0}
        self.extraction_timestamp = datetime.now()
        self.explanation_cache: Dict[str, str] = {}
    
    def set_type(self, figure_type: str) -> None:
        """Set figure type with validation"""
        valid_types = ["line_plot", "bar_chart", "scatter", "heatmap", 
                      "histogram", "pie_chart", "box_plot", "image", "table"]
        if figure_type not in valid_types:
            raise ValueError(f"Invalid figure type: {figure_type}")
        self.type = figure_type
    
    def cache_explanation(self, mode: str, explanation: str) -> None:
        """Cache explanation for specific mode"""
        self.explanation_cache[mode] = explanation
    
    def get_cached_explanation(self, mode: str) -> Optional[str]:
        """Retrieve cached explanation"""
        return self.explanation_cache.get(mode)
    
    def is_high_quality(self, threshold: int = 70) -> bool:
        """Check if figure meets quality threshold"""
        return self.quality_score >= threshold
    
    def __repr__(self) -> str:
        return f"Figure(id={self.figure_id}, page={self.page_number}, type={self.type})"
```

---

### Layer 2: Service Objects

#### RAGPipeline Service

```mermaid
classDiagram
    class RAGPipeline {
        -faiss_index: FAISSIndex
        -session_store: SessionStore
        -embedding_service: EmbeddingService
        -llm_factory: LLMFactory
        -cache: dict
        +process_question(question: str, session_id: str) dict
        -retrieve_context(question: str, session_id: str) list
        -build_prompt(question: str, context: str, history: list) str
        -call_llm(prompt: str, model: str) str
        -parse_response(response: str) dict
    }
    
    class EmbeddingService {
        -model: SentenceTransformer
        +encode(text: str) ndarray
        +encode_batch(texts: list) list
    }
    
    class FAISSIndex {
        -indices: dict
        +add(session_id: str, vectors: ndarray) void
        +search(session_id: str, query_vector: ndarray, k: int) list
    }
    
    RAGPipeline --> FAISSIndex
    RAGPipeline --> EmbeddingService
    RAGPipeline --> SessionStore
    RAGPipeline --> LLMFactory
```

**RAGPipeline Implementation:**
```python
class RAGPipeline:
    """Service implementing Retrieval-Augmented Generation"""
    def __init__(self):
        self.faiss_index = FAISSIndex()
        self.session_store = SessionStore()
        self.embedding_service = EmbeddingService()
        self.llm_factory = LLMFactory()
        self.query_cache = {}
    
    def process_question(self, question: str, session_id: str, model: str = "groq") -> dict:
        """Process question through RAG pipeline"""
        try:
            # Step 1: Retrieve context
            context_chunks = self._retrieve_context(question, session_id, k=5)
            
            # Step 2: Get chat history
            session = self.session_store.get_session(session_id)
            history = self._format_history(session.chat_history, limit=10)
            
            # Step 3: Build prompt
            prompt = self._build_prompt(question, context_chunks, history)
            
            # Step 4: Call LLM with failover
            start_time = time.time()
            response = self.llm_factory.failover_call(prompt)
            generation_time = int((time.time() - start_time) * 1000)
            
            # Step 5: Parse and store response
            message = self._create_assistant_message(
                response, 
                model, 
                [chunk.chunk_id for chunk in context_chunks],
                generation_time
            )
            
            session.add_message(message)
            
            return {
                "response": response,
                "source_chunks": [
                    {
                        "chunk_id": chunk.chunk_id,
                        "text": chunk.text,
                        "page": chunk.page_number
                    }
                    for chunk in context_chunks
                ],
                "generation_time_ms": generation_time,
                "model_used": model
            }
        except Exception as e:
            logger.error(f"RAG pipeline failed: {e}")
            raise
    
    def _retrieve_context(self, question: str, session_id: str, k: int = 5) -> List[Chunk]:
        """Retrieve relevant chunks using FAISS"""
        # Embed question
        query_vector = self.embedding_service.encode(question)
        
        # Search FAISS index
        similar_indices = self.faiss_index.search(session_id, query_vector, k)
        
        # Get chunks from session
        session = self.session_store.get_session(session_id)
        chunks = [session.chunks[idx] for idx in similar_indices]
        
        return chunks
    
    def _build_prompt(self, question: str, chunks: List[Chunk], history: str) -> str:
        """Build LLM prompt with context and history"""
        context = "\n\n".join([f"[Chunk {i}]\n{chunk.text}" 
                               for i, chunk in enumerate(chunks, 1)])
        
        prompt = f"""You are a research paper analysis assistant. Use the provided context to answer the question.

CONTEXT:
{context}

PREVIOUS CONVERSATION:
{history}

QUESTION:
{question}

ANSWER:"""
        return prompt
    
    def _format_history(self, messages: List[Message], limit: int = 10) -> str:
        """Format chat history for context"""
        recent_messages = messages[-limit*2:]  # Get user + assistant pairs
        formatted = []
        for msg in recent_messages:
            role = "User" if msg.is_user_message() else "Assistant"
            formatted.append(f"{role}: {msg.content}")
        return "\n".join(formatted)
```

---

#### FigureExtractService

```python
class FigureExtractService:
    """Service for extracting figures from PDFs"""
    def __init__(self):
        self.extractor = FigureExtractor()
        self.refiner = FigureRefiner()
        self.session_store = SessionStore()
        self.observers: List[ExtractionObserver] = []
    
    def extract_and_store(self, session_id: str, pdf_path: str) -> List[Figure]:
        """Extract figures from PDF and store in session"""
        session = self.session_store.get_session(session_id)
        
        # Notify observers
        self._notify_started(session_id)
        
        try:
            # Extract raw figures
            raw_figures = self.extractor.extract(pdf_path)
            
            # Refine figures
            refined_figures = self.refiner.refine(raw_figures)
            
            # Store in session
            for figure in refined_figures:
                session.add_figure(figure)
                self._notify_figure_extracted(figure)
            
            self._notify_complete(session_id, len(refined_figures))
            
            return refined_figures
        except Exception as e:
            logger.error(f"Figure extraction failed: {e}")
            raise
    
    def attach_observer(self, observer: ExtractionObserver) -> None:
        self.observers.append(observer)
    
    def _notify_started(self, session_id: str) -> None:
        for observer in self.observers:
            observer.on_extraction_started(session_id)
    
    def _notify_figure_extracted(self, figure: Figure) -> None:
        for observer in self.observers:
            observer.on_figure_extracted(figure)
    
    def _notify_complete(self, session_id: str, count: int) -> None:
        for observer in self.observers:
            observer.on_extraction_complete(session_id, count)
```

---

#### FigureExplainService

```python
class FigureExplainService:
    """Service for generating figure explanations"""
    def __init__(self):
        self.strategies = {
            "brief": BriefExplanation(),
            "detailed": DetailedExplanation(),
            "technical": TechnicalExplanation(),
            "layman": LaymanExplanation()
        }
        self.cache = ExplanationCache()
        self.llm_factory = LLMFactory()
    
    def explain(self, figure: Figure, mode: str = "detailed", 
                regenerate: bool = False) -> dict:
        """Generate explanation for figure"""
        cache_key = (figure.figure_id, mode)
        
        # Check cache if not regenerating
        if not regenerate and self.cache.exists(cache_key):
            cached = self.cache.get(cache_key)
            return {
                "explanation": cached,
                "cached": True,
                "mode": mode
            }
        
        # Generate new explanation
        try:
            strategy = self.strategies.get(mode, self.strategies["detailed"])
            llm = self.llm_factory.get_llm("groq")
            
            start_time = time.time()
            explanation = strategy.generate(figure, llm)
            generation_time = int((time.time() - start_time) * 1000)
            
            # Store in cache
            self.cache.set(cache_key, explanation)
            
            return {
                "explanation": explanation,
                "cached": False,
                "mode": mode,
                "generation_time_ms": generation_time
            }
        except Exception as e:
            logger.error(f"Figure explanation failed: {e}")
            raise
    
    def explain_batch(self, figures: List[Figure], mode: str = "brief") -> dict:
        """Generate explanations for multiple figures"""
        explanations = {}
        for figure in figures:
            try:
                result = self.explain(figure, mode)
                explanations[figure.figure_id] = result
            except Exception as e:
                logger.warning(f"Failed to explain figure {figure.figure_id}: {e}")
                explanations[figure.figure_id] = {"error": str(e)}
        
        return explanations
```

---

### Layer 3: Repository Objects

#### SessionStore Repository

```python
class SessionStore:
    """Repository for session data persistence and retrieval"""
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance.sessions = {}
                    cls._instance.lock = threading.Lock()
                    cls._instance.cleanup_task = cls._start_cleanup_task()
        return cls._instance
    
    def create_session(self, session_id: str) -> Session:
        """Create new session"""
        with self.lock:
            if session_id in self.sessions:
                raise ValueError(f"Session {session_id} already exists")
            
            session = Session(session_id)
            self.sessions[session_id] = session
            return session
    
    def get_session(self, session_id: str) -> Session:
        """Retrieve session by ID"""
        with self.lock:
            if session_id not in self.sessions:
                raise SessionNotFoundException(f"Session {session_id} not found")
            
            session = self.sessions[session_id]
            session.touch()  # Update last access time
            
            if session.is_expired():
                logger.warning(f"Session {session_id} has expired")
                del self.sessions[session_id]
                raise SessionExpiredException(f"Session {session_id} has expired")
            
            return session
    
    def delete_session(self, session_id: str) -> None:
        """Delete session and cleanup resources"""
        with self.lock:
            if session_id in self.sessions:
                del self.sessions[session_id]
                logger.info(f"Session {session_id} deleted")
    
    def get_all_sessions(self) -> List[Session]:
        """Get all active sessions"""
        with self.lock:
            return list(self.sessions.values())
    
    def cleanup_expired_sessions(self) -> int:
        """Remove expired sessions"""
        with self.lock:
            expired_sessions = [
                sid for sid, session in self.sessions.items()
                if session.is_expired()
            ]
            for sid in expired_sessions:
                del self.sessions[sid]
            
            if expired_sessions:
                logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")
            
            return len(expired_sessions)
    
    @staticmethod
    def _start_cleanup_task():
        """Start background task to cleanup expired sessions"""
        def cleanup():
            while True:
                try:
                    SessionStore()._instance.cleanup_expired_sessions()
                    time.sleep(3600)  # Run every hour
                except Exception as e:
                    logger.error(f"Cleanup task error: {e}")
        
        thread = threading.Thread(target=cleanup, daemon=True)
        thread.start()
        return thread
```

---

#### FAISSIndex Repository

```python
class FAISSIndex:
    """Repository for FAISS vector indices"""
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance.indices = {}
                    cls._instance.mappings = {}
                    cls._instance.lock = threading.Lock()
        return cls._instance
    
    def create_index(self, session_id: str, dimension: int = 384) -> None:
        """Create FAISS index for session"""
        with self.lock:
            if session_id in self.indices:
                raise ValueError(f"Index for session {session_id} already exists")
            
            index = faiss.IndexFlatL2(dimension)
            self.indices[session_id] = index
            self.mappings[session_id] = []
    
    def add_vectors(self, session_id: str, vectors: np.ndarray, 
                   chunk_ids: List[str]) -> None:
        """Add vectors to session index"""
        with self.lock:
            if session_id not in self.indices:
                raise ValueError(f"No index for session {session_id}")
            
            if len(vectors) != len(chunk_ids):
                raise ValueError("Vectors and chunk_ids must have same length")
            
            index = self.indices[session_id]
            index.add(vectors.astype(np.float32))
            self.mappings[session_id].extend(chunk_ids)
    
    def search(self, session_id: str, query_vector: np.ndarray, 
              k: int = 5) -> List[int]:
        """Search FAISS index for similar vectors"""
        with self.lock:
            if session_id not in self.indices:
                raise ValueError(f"No index for session {session_id}")
            
            index = self.indices[session_id]
            distances, indices = index.search(
                query_vector.astype(np.float32).reshape(1, -1), 
                k
            )
            
            return indices[0].tolist()
    
    def delete_index(self, session_id: str) -> None:
        """Delete index for session"""
        with self.lock:
            if session_id in self.indices:
                del self.indices[session_id]
                del self.mappings[session_id]
```

---

#### ExplanationCache Repository

```python
class ExplanationCache:
    """LRU Cache for figure explanations"""
    def __init__(self, max_size: int = 512):
        self.cache = OrderedDict()
        self.max_size = max_size
        self.lock = threading.Lock()
        self.hit_count = 0
        self.miss_count = 0
    
    def get(self, key: Tuple[str, str]) -> str:
        """Retrieve explanation from cache"""
        with self.lock:
            if key not in self.cache:
                self.miss_count += 1
                raise KeyError(f"Key {key} not in cache")
            
            # Move to end (mark as recently used)
            self.cache.move_to_end(key)
            self.hit_count += 1
            
            return self.cache[key]
    
    def set(self, key: Tuple[str, str], value: str) -> None:
        """Store explanation in cache"""
        with self.lock:
            if key in self.cache:
                self.cache.move_to_end(key)
            else:
                if len(self.cache) >= self.max_size:
                    # Remove least recently used
                    self.cache.popitem(last=False)
            
            self.cache[key] = value
    
    def exists(self, key: Tuple[str, str]) -> bool:
        """Check if key exists in cache"""
        with self.lock:
            return key in self.cache
    
    def clear(self) -> None:
        """Clear entire cache"""
        with self.lock:
            self.cache.clear()
            self.hit_count = 0
            self.miss_count = 0
    
    def get_stats(self) -> dict:
        """Get cache hit/miss statistics"""
        with self.lock:
            total = self.hit_count + self.miss_count
            hit_rate = (self.hit_count / total * 100) if total > 0 else 0
            
            return {
                "size": len(self.cache),
                "max_size": self.max_size,
                "hit_count": self.hit_count,
                "miss_count": self.miss_count,
                "hit_rate_percent": hit_rate
            }
```

---

## Frontend Object Design

### React Component Hierarchy

#### Root Component (App.jsx)

```mermaid
classDiagram
    class AppComponent {
        -sessionId: string
        -currentPDF: PDFInfo
        -selectedFigure: Figure
        -chatMessages: Message[]
        +useState()
        +useEffect()
        +handlePDFUpload()
        +handleChatMessage()
        +handleSelectFigure()
        +render()
    }
    
    class PDFViewerComponent {
        -pdfFile: File
        -currentPage: number
        -scale: number
        +renderPages()
        +handlePageChange()
        +handleZoom()
        +render()
    }
    
    class ChatPanelComponent {
        -messages: Message[]
        -model: string
        -inputValue: string
        +handleSendMessage()
        +handleModelChange()
        +renderMessages()
        +render()
    }
    
    class FigureExplorerComponent {
        -figures: Figure[]
        -selectedFigures: Figure[]
        -filterType: string
        +handleFilterChange()
        +handleSelectFigure()
        +renderGallery()
        +render()
    }
    
    AppComponent --> PDFViewerComponent
    AppComponent --> ChatPanelComponent
    AppComponent --> FigureExplorerComponent
```

**App Component Structure:**
```jsx
function App() {
    // State Management
    const [sessionId, setSessionId] = useState(null);
    const [currentPDF, setCurrentPDF] = useState(null);
    const [chatMessages, setChatMessages] = useState([]);
    const [figures, setFigures] = useState([]);
    const [selectedFigure, setSelectedFigure] = useState(null);
    const [currentModel, setCurrentModel] = useState("groq");
    
    // Initialize session on mount
    useEffect(() => {
        const stored = localStorage.getItem('arxivmind_session');
        if (stored) setSessionId(stored);
    }, []);
    
    // Event Handlers
    const handlePDFUpload = async (file) => {
        const formData = new FormData();
        formData.append('pdf_file', file);
        
        const response = await fetch('/api/v1/session/create', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        setSessionId(data.session_id);
        setCurrentPDF(data);
        localStorage.setItem('arxivmind_session', data.session_id);
    };
    
    const handleChatMessage = async (message) => {
        const response = await fetch('/api/v1/chat/ask', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: sessionId,
                question: message,
                model: currentModel
            })
        });
        
        const result = await response.json();
        setChatMessages([...chatMessages, 
            { role: 'user', content: message },
            { role: 'assistant', content: result.response }
        ]);
    };
    
    // Render
    return (
        <div className="app">
            <Header />
            <div className="main-container">
                <Sidebar>
                    <PaperInfo pdf={currentPDF} />
                    <SectionsPanel />
                    <NotesPanel />
                </Sidebar>
                <div className="content">
                    <PDFViewer pdf={currentPDF} onUpload={handlePDFUpload} />
                    <ChatPanel 
                        messages={chatMessages} 
                        onSendMessage={handleChatMessage}
                        model={currentModel}
                        onModelChange={setCurrentModel}
                    />
                </div>
                <div className="right-panel">
                    <FigureExplorer 
                        figures={figures}
                        selectedFigure={selectedFigure}
                        onSelectFigure={setSelectedFigure}
                    />
                </div>
            </div>
        </div>
    );
}
```

---

#### ChatPanel Component

```jsx
function ChatPanel({ messages, onSendMessage, model, onModelChange }) {
    const [inputValue, setInputValue] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const messageEndRef = useRef(null);
    
    const scrollToBottom = () => {
        messageEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };
    
    useEffect(() => {
        scrollToBottom();
    }, [messages]);
    
    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!inputValue.trim()) return;
        
        setIsLoading(true);
        try {
            await onSendMessage(inputValue);
            setInputValue('');
        } finally {
            setIsLoading(false);
        }
    };
    
    return (
        <div className="chat-panel">
            <ModelSelector value={model} onChange={onModelChange} />
            
            <div className="messages-container">
                {messages.map((msg, idx) => (
                    <ChatMessage 
                        key={idx}
                        role={msg.role}
                        content={msg.content}
                        sources={msg.sources}
                    />
                ))}
                <div ref={messageEndRef} />
            </div>
            
            <form onSubmit={handleSubmit} className="input-form">
                <input
                    type="text"
                    value={inputValue}
                    onChange={(e) => setInputValue(e.target.value)}
                    placeholder="Ask a question about the paper..."
                    disabled={isLoading}
                />
                <button type="submit" disabled={isLoading}>
                    {isLoading ? 'Sending...' : 'Send'}
                </button>
            </form>
        </div>
    );
}
```

---

#### FigureExplorer Component

```jsx
function FigureExplorer({ figures, selectedFigure, onSelectFigure }) {
    const [filterType, setFilterType] = useState('all');
    const [searchQuery, setSearchQuery] = useState('');
    const [filteredFigures, setFilteredFigures] = useState(figures);
    
    useEffect(() => {
        let filtered = figures;
        
        if (filterType !== 'all') {
            filtered = filtered.filter(f => f.type === filterType);
        }
        
        if (searchQuery) {
            filtered = filtered.filter(f =>
                f.caption.toLowerCase().includes(searchQuery.toLowerCase()) ||
                f.title.toLowerCase().includes(searchQuery.toLowerCase())
            );
        }
        
        setFilteredFigures(filtered);
    }, [figures, filterType, searchQuery]);
    
    return (
        <div className="figure-explorer">
            <div className="toolbar">
                <input
                    type="text"
                    placeholder="Search figures..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                />
                <select value={filterType} onChange={(e) => setFilterType(e.target.value)}>
                    <option value="all">All Types</option>
                    <option value="line_plot">Line Plots</option>
                    <option value="bar_chart">Bar Charts</option>
                    <option value="scatter">Scatter Plots</option>
                    <option value="heatmap">Heatmaps</option>
                </select>
            </div>
            
            <div className="figure-gallery">
                {filteredFigures.map(figure => (
                    <FigureCard
                        key={figure.figure_id}
                        figure={figure}
                        isSelected={selectedFigure?.figure_id === figure.figure_id}
                        onSelect={() => onSelectFigure(figure)}
                    />
                ))}
            </div>
            
            {selectedFigure && (
                <FigureModal 
                    figure={selectedFigure}
                    onClose={() => onSelectFigure(null)}
                />
            )}
        </div>
    );
}
```

---

#### FigureModal Component

```jsx
function FigureModal({ figure, onClose }) {
    const [explanation, setExplanation] = useState(null);
    const [mode, setMode] = useState('detailed');
    const [isLoading, setIsLoading] = useState(false);
    const [isZoomed, setIsZoomed] = useState(false);
    const [scale, setScale] = useState(1);
    const [offset, setOffset] = useState({ x: 0, y: 0 });
    const imageRef = useRef(null);
    
    useEffect(() => {
        loadExplanation();
    }, [figure, mode]);
    
    const loadExplanation = async () => {
        setIsLoading(true);
        try {
            const response = await fetch(
                `/api/v1/figures/${sessionId}/${figure.figure_id}/explain`,
                {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ mode, regenerate: false })
                }
            );
            
            const data = await response.json();
            setExplanation(data.explanation);
        } finally {
            setIsLoading(false);
        }
    };
    
    const handleZoom = () => {
        setIsZoomed(!isZoomed);
        setScale(1);
        setOffset({ x: 0, y: 0 });
    };
    
    const handleWheel = (e) => {
        if (!isZoomed) return;
        
        e.preventDefault();
        const delta = e.deltaY > 0 ? 0.9 : 1.1;
        const newScale = Math.min(Math.max(scale * delta, 0.5), 3);
        setScale(newScale);
    };
    
    const handleDrag = (e) => {
        if (!isZoomed || e.buttons !== 1) return;
        
        setOffset({
            x: offset.x + e.movementX,
            y: offset.y + e.movementY
        });
    };
    
    return (
        <div className="figure-modal" onClick={onClose}>
            <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                <div className="figure-section">
                    <FigureToolbar 
                        isZoomed={isZoomed}
                        onZoom={handleZoom}
                        onClose={onClose}
                    />
                    
                    <div 
                        className="figure-image-container"
                        onWheel={handleWheel}
                        onMouseMove={handleDrag}
                    >
                        <img
                            ref={imageRef}
                            src={figure.image_url}
                            alt={figure.caption}
                            style={isZoomed ? {
                                transform: `scale(${scale}) translate(${offset.x}px, ${offset.y}px)`,
                                cursor: 'grab'
                            } : {}}
                            onDoubleClick={handleZoom}
                        />
                    </div>
                    
                    <div className="figure-caption">
                        <strong>{figure.title}</strong>
                        <p>{figure.caption}</p>
                    </div>
                </div>
                
                <FigureExplainPanel 
                    figure={figure}
                    explanation={explanation}
                    mode={mode}
                    isLoading={isLoading}
                    onModeChange={setMode}
                    onRegenerate={() => loadExplanation()}
                />
            </div>
        </div>
    );
}
```

---

#### FigureExplainPanel Component

```jsx
function FigureExplainPanel({ figure, explanation, mode, isLoading, onModeChange, onRegenerate }) {
    const modes = ['brief', 'detailed', 'technical', 'layman'];
    
    return (
        <div className="figure-explain-panel">
            <div className="mode-tabs">
                {modes.map(m => (
                    <button
                        key={m}
                        className={`tab ${mode === m ? 'active' : ''}`}
                        onClick={() => onModeChange(m)}
                    >
                        {m.charAt(0).toUpperCase() + m.slice(1)}
                    </button>
                ))}
            </div>
            
            <div className="explanation-content">
                {isLoading ? (
                    <div className="loading">
                        <FigureSkeleton />
                    </div>
                ) : explanation ? (
                    <div className="explanation-text">
                        {explanation}
                    </div>
                ) : (
                    <div className="no-explanation">
                        No explanation available
                    </div>
                )}
            </div>
            
            <button className="regenerate-btn" onClick={onRegenerate}>
                🔄 Regenerate Explanation
            </button>
        </div>
    );
}
```

---

## Error Handling & Validation Design

### Custom Exception Hierarchy

```python
class ArxivMindException(Exception):
    """Base exception for ArxivMind"""
    pass

class SessionException(ArxivMindException):
    """Session-related errors"""
    pass

class SessionNotFoundException(SessionException):
    """Session not found"""
    pass

class SessionExpiredException(SessionException):
    """Session has expired"""
    pass

class PDFException(ArxivMindException):
    """PDF processing errors"""
    pass

class PDFValidationError(PDFException):
    """PDF validation failed"""
    pass

class PDFParsingError(PDFException):
    """PDF parsing failed"""
    pass

class LLMException(ArxivMindException):
    """LLM provider errors"""
    pass

class LLMTimeoutError(LLMException):
    """LLM request timed out"""
    pass

class LLMProviderError(LLMException):
    """LLM provider is unavailable"""
    pass

class FigureException(ArxivMindException):
    """Figure extraction/processing errors"""
    pass

class FigureExtractionError(FigureException):
    """Figure extraction failed"""
    pass

class CacheException(ArxivMindException):
    """Cache operation errors"""
    pass
```

---

### Input Validation Design

```python
class Validator:
    """Centralized input validation"""
    
    @staticmethod
    def validate_pdf_file(file: UploadFile) -> bool:
        """Validate uploaded PDF"""
        # Check file extension
        if not file.filename.lower().endswith('.pdf'):
            raise PDFValidationError("File must be PDF")
        
        # Check file size
        if file.size > 50 * 1024 * 1024:  # 50MB limit
            raise PDFValidationError("PDF too large (max 50MB)")
        
        # Check magic bytes
        header = file.file.read(4)
        file.file.seek(0)
        if header != b'%PDF':
            raise PDFValidationError("Invalid PDF format")
        
        return True
    
    @staticmethod
    def validate_question(question: str) -> bool:
        """Validate chat question"""
        if not question or not question.strip():
            raise ValueError("Question cannot be empty")
        
        if len(question) < 3:
            raise ValueError("Question too short (min 3 chars)")
        
        if len(question) > 1000:
            raise ValueError("Question too long (max 1000 chars)")
        
        # Check for SQL injection patterns
        dangerous_patterns = ["DROP", "DELETE", "INSERT", "--", "/*"]
        if any(pattern in question.upper() for pattern in dangerous_patterns):
            raise ValueError("Question contains invalid characters")
        
        return True
    
    @staticmethod
    def validate_session_id(session_id: str) -> bool:
        """Validate session ID format"""
        try:
            uuid.UUID(session_id)
            return True
        except ValueError:
            raise ValueError("Invalid session ID format")
```

---

## State Management Design

### Session State Management

```jsx
// Context API for global state management
const SessionContext = createContext();

function SessionProvider({ children }) {
    const [sessionId, setSessionId] = useState(null);
    const [currentPDF, setCurrentPDF] = useState(null);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState(null);
    
    useEffect(() => {
        const stored = localStorage.getItem('arxivmind_session');
        if (stored) setSessionId(stored);
    }, []);
    
    const value = {
        sessionId,
        setSessionId,
        currentPDF,
        setCurrentPDF,
        isLoading,
        setIsLoading,
        error,
        setError
    };
    
    return (
        <SessionContext.Provider value={value}>
            {children}
        </SessionContext.Provider>
    );
}

function useSession() {
    const context = useContext(SessionContext);
    if (!context) {
        throw new Error('useSession must be used within SessionProvider');
    }
    return context;
}
```

---

## Object Lifecycle Management

### PDF Upload Lifecycle

```
1. User selects PDF
   ↓
2. Frontend validates file (size, format)
   ↓
3. Frontend uploads to /api/v1/session/create
   ↓
4. Backend validates PDF (magic bytes, readability)
   ↓
5. Backend creates Session object
   ↓
6. Backend creates PDFParser
   ↓
7. Backend extracts text and chunks
   ↓
8. Backend generates embeddings
   ↓
9. Backend stores chunks in SessionStore
   ↓
10. Backend adds vectors to FAISS index
   ↓
11. Backend returns session_id to frontend
   ↓
12. Frontend stores session_id in localStorage
   ↓
13. Frontend displays PDF and chat interface
```

---

### Chat Message Lifecycle

```
1. User types question and submits
   ↓
2. Frontend creates Message object (role=user)
   ↓
3. Frontend sends POST /api/v1/chat/ask
   ↓
4. Backend validates question
   ↓
5. Backend retrieves session from SessionStore
   ↓
6. Backend embeds question
   ↓
7. Backend searches FAISS for similar chunks
   ↓
8. Backend builds LLM prompt with context
   ↓
9. Backend calls Groq LLM (with timeout)
   ↓
10. If Groq times out, tries Gemini
   ↓
11. Backend creates Message object (role=assistant)
   ↓
12. Backend stores messages in session.chat_history
   ↓
13. Backend returns response + sources
   ↓
14. Frontend displays message + citations
```

---

### Figure Extraction Lifecycle

```
1. Backend detects figures in PDF (background)
   ↓
2. FigureExtractor notifies observers (extraction_started)
   ↓
3. FigureExtractor renders pages @ 150 DPI
   ↓
4. FigureExtractor detects regions in images
   ↓
5. FigureExtractor extracts figure images
   ↓
6. FigureRefiner classifies type
   ↓
7. FigureRefiner scores quality
   ↓
8. FigureRefiner extracts caption
   ↓
9. FigureExtractor notifies observers (figure_extracted)
   ↓
10. FigureExtractor deduplicates similar figures
   ↓
11. Backend creates Figure objects
   ↓
12. Backend stores figures in session.figures
   ↓
13. FigureExtractor notifies observers (extraction_complete)
   ↓
14. Frontend fetches figures from /api/v1/figures/{session_id}
   ↓
15. Frontend displays figure gallery
```

---

## Design Patterns Summary

| Pattern | Location | Purpose |
|---------|----------|---------|
| **Factory** | LLMFactory | Create LLM providers without specifying concrete types |
| **Singleton** | SessionStore, FAISSIndex | Ensure single instance managing shared resources |
| **Strategy** | Explanation modes | Encapsulate different explanation algorithms |
| **Observer** | Figure extraction | Notify UI of extraction progress |
| **Adapter** | PDFAdapter | Adapt different PDF libraries to common interface |
| **Repository** | SessionStore, FAISSIndex | Abstract data access logic |
| **Decorator** | Message metadata | Add metadata to messages without modifying class |
| **Template Method** | LLMProvider | Define skeleton of LLM calls, let subclasses fill details |

---

## Conclusion

The ArxivMind object design follows industry best practices with clear separation of concerns:

- **Domain Objects**: Pure data models (PDF, Session, Chunk, Message, Figure)
- **Service Objects**: Business logic (RAGPipeline, FigureExtractService, FigureExplainService)
- **Repository Objects**: Data persistence (SessionStore, FAISSIndex, ExplanationCache)
- **Factory Objects**: Object creation (LLMFactory, ComponentFactory)
- **React Components**: Reusable UI building blocks with hooks for state management

This design ensures:
- ✅ High cohesion and low coupling
- ✅ Easy testing through dependency injection
- ✅ Scalability through factory and strategy patterns
- ✅ Maintainability through clear responsibilities
- ✅ Reusability through component-based architecture

---

**Document Sign-Off**
- **Prepared by**: Project Team
- **Date**: April 26, 2026
- **Status**: Ready for Implementation
- **Version**: 1.0

---

*This Object Design document provides detailed OOP design for all 6 implemented sprints of ArxivMind. This object design integrates all implemented sprints into a unified class-level architecture.*
