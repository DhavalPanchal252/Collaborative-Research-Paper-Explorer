    # System Testing: Black Box & Acceptance Level Test Cases

## 1. Overview
This document outlines the System Testing phase for the **ArxivMind** application. Unlike White Box testing (which verifies internal code paths and algorithms), System Testing evaluates the fully integrated application from an end-user perspective. 

This phase is divided into two primary categories:
1. **Black Box Testing:** Verifying the system's input/output behavior against functional specifications without knowledge of the internal code structure.
2. **Acceptance Level Testing (UAT):** Validating that the system meets the core business requirements and user stories defined at the start of the project.

System testing validates the complete end-to-end flow of the application, from user input to final response generation.

---

## 2. Test Coverage Scope

The system testing covers all major user-facing functionalities including PDF upload, conversational querying, figure extraction, explanation services, and citation graph generation.

---

## 3. Black Box Test Cases

Black box testing ensures that the system handles expected user interactions and unexpected errors gracefully through the User Interface (UI).

### Test Category: Document Upload
| Test ID | Test Description | Input / Action | Expected Output | Pass/Fail |
| :--- | :--- | :--- | :--- | :--- |
| **BB-01** | Upload valid PDF | User uploads a standard academic PDF (<20MB). | System displays upload progress, extracts text, and initializes the chat session. Success message is shown. | ✅ Pass |
| **BB-02** | Upload invalid file format | User attempts to upload a `.docx` or `.jpg` file. | System blocks the upload and displays an error: "Only PDF files are accepted." | ✅ Pass |
| **BB-03** | Upload oversized PDF | User uploads a PDF larger than the 20MB limit. | System rejects the file and displays an error: "File exceeds the size limit." | ✅ Pass |

### Test Category: AI Chat & RAG Interaction
| Test ID | Test Description | Input / Action | Expected Output | Pass/Fail |
| :--- | :--- | :--- | :--- | :--- |
| **BB-04** | Document-specific query | User asks: "What dataset was used in this paper?" | AI answers accurately based *only* on the document context and provides a clickable source citation. | ✅ Pass |
| **BB-05** | Casual conversation | User says: "Hello" or "Thanks". | AI responds conversationally without attempting to search the document (bypasses RAG). | ✅ Pass |
| **BB-06** | Out-of-context query | User asks: "What is the capital of France?" | AI politely informs the user that the answer cannot be found in the uploaded document (Anti-hallucination guardrail). | ✅ Pass |

### Test Category: Text & Figure Explanation
| Test ID | Test Description | Input / Action | Expected Output | Pass/Fail |
| :--- | :--- | :--- | :--- | :--- |
| **BB-07** | Explain selected text | User highlights a complex paragraph in the PDF and clicks "Explain". | A side-panel opens providing a simplified, plain-English summary of the highlighted text. | ✅ Pass |
| **BB-08** | Extract Figures | User opens the "Figures" tab. | System displays a gallery of all diagrams, charts, and images successfully extracted from the PDF. | ✅ Pass |
| **BB-09** | Deep Figure Explanation | User clicks "Explain" on a complex diagram. | AI generates a structured analysis (Mechanism, Implication, Summary) specific to the figure type. | ✅ Pass |

### Test Category: Citation Graph
| Test ID | Test Description | Input / Action | Expected Output | Pass/Fail |
| :--- | :--- | :--- | :--- | :--- |
| **BB-10** | Generate Citation Graph | User clicks the "Citation Graph" tab. | System securely connects to external APIs (Semantic Scholar/OpenAlex) and renders an interactive node-edge graph of related papers. | ✅ Pass |

### Test Category: Edge Cases (Error Handling)
| Test ID | Test Description | Input / Action | Expected Output | Pass/Fail |
| :--- | :--- | :--- | :--- | :--- |
| **BB-11** | Empty query | User submits an empty string (`""`) as a question. | System blocks submission and displays a validation error. | ✅ Pass |
| **BB-12** | No PDF uploaded | User asks a question without uploading a document. | System returns an error: "Upload required." | ✅ Pass |
| **BB-13** | Large query | User submits a question with 2000+ characters. | System safely truncates or handles the input without crashing. | ✅ Pass |
| **BB-14** | Network/API failure | Disconnect internet during query | System shows retry/error message | ⚠️ Handled |

---

## 4. Acceptance Level Test Cases (User Acceptance Testing)

Acceptance testing ensures the software satisfies the primary User Stories. These tests validate the "definition of done" for the core features from the perspective of our target persona: an academic researcher or student.

| UAT ID | User Story | Acceptance Criteria | Validation Result |
| :--- | :--- | :--- | :--- |
| **UAT-01** | *As a researcher, I want to upload a research paper so that the AI can analyze it.* | - User can easily locate the upload button.<br>- PDF renders perfectly in the built-in viewer.<br>- AI system successfully reads and indexes the document for future questions. | **Accepted** |
| **UAT-02** | *As a student, I want to ask questions about the paper and receive cited answers so I don't have to read the whole document.* | - User can type a question in the chat sidebar.<br>- Response is accurate to the document.<br>- Response contains a citation button that highlights the exact source text in the PDF viewer. | **Accepted** |
| **UAT-03** | *As a reader, I want to select dense text and have it simplified so I can understand complex jargon.* | - User can drag to highlight text in the PDF.<br>- A context menu appears with an "Explain" option.<br>- The explanation is easy to read and accurate. | **Accepted** |
| **UAT-04** | *As a researcher, I want the AI to interpret complex charts and diagrams for me.* | - Figures are automatically extracted and listed.<br>- Clicking a figure opens a modal with a detailed AI explanation of the figure's mechanism and significance to the paper. | **Accepted** |
| **UAT-05** | *As a student, I want to find related papers easily to build my literature review.* | - Citation graph visualizes papers connected to the current document.<br>- User can click nodes to view abstract and metadata of related work. | **Accepted** |

## 5. Test Environment

- **Operating System:** Windows 10 / Linux
- **Browser:** Google Chrome
- **Backend Framework:** FastAPI
- **Frontend:** React (Vite)
- **LLM Providers:** Groq, Gemini
- **Vector Database:** FAISS

## 6. Testing Conclusion
The System Testing phase confirms that **ArxivMind** operates correctly from end-to-end. The Black Box tests successfully validated data validation, error handling, and core feature execution. The Acceptance Level Tests verified that the final product actively solves the problems outlined in the initial user requirements, rendering the system ready for production use. The testing also validates the robustness of the system against edge cases and ensures reliable behavior under different user scenarios.
