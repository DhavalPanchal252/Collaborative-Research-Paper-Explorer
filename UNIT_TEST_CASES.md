# 7) Unit Testing

## Overview
Unit testing validates individual components of the system in isolation to ensure correctness of logic at the function level. Tests were implemented using PyTest, with external dependencies such as LLM APIs and FAISS mocked using unittest.mock to ensure deterministic behavior.

This unit testing approach follows White Box Testing principles, where internal logic, conditions, and execution paths of functions are verified directly. 100% coverage was achieved by designing test cases that explicitly trigger all branches and conditions in the code, including edge cases such as empty inputs, large inputs, and boundary limits. Monkeypatching and mocking were used to simulate rare scenarios and ensure no code path remains untested.

The testing process ensures that each layer (utility, service, and API) is validated independently before integration.

**Coverage Methodology:** The coverage strategy employs line-by-line instrumentation to ensure execution paths are fully exercised. By mapping the call graph, we ensure that every logical branch is reached. The following diagram illustrates our verification flow: [Test Harness] -> [Mock Service Injection] -> [Unit Under Test] -> [Coverage Analysis].

Below is the formalized test plan for the core algorithmic modules, demonstrating the exact inputs, expected outputs, and validation status for our White Box unit tests.

---

## Module 1: LLM Utilities (`app/services/llm/llm_utils.py`)
This module handles all pre-processing, intent detection, and context management before queries are sent to the LLM.

| Test ID | Function Under Test | Test Scenario | Input / Parameters | Expected Output / Behavior | Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **UT-01** | `is_casual()` | Empty, None, or pure whitespace | `""`, `"  \n "` | Returns `False` cleanly | ✅ Pass |
| **UT-02** | `is_casual()` | Valid casual greeting/closure | `"ok"`, `"thanks."` | Returns `True` (case-insensitive checks) | ✅ Pass |
| **UT-03** | `get_casual_reply()` | Reply rotation bounds | Indices matching and exceeding array length | Modulo handles overflow, returns valid string | ✅ Pass |
| **UT-04** | `detect_intent()` | Multiple constraint intents | `"make it brief"`, `"explain simply"` | Returns exact string key: `"brief"`, `"simple"` | ✅ Pass |
| **UT-05** | `is_followup()` | Anaphoric reference matching | `"expand on it"`, `"what about her"` | Returns `True` via regex hits | ✅ Pass |
| **UT-06** | `_assess_context()` | Prompt text length boundary limits | String below vs above internal threshold | Threshold hit returns `is_weak=False` | ✅ Pass |
| **UT-07** | `_format_history()` | Force truncation limit (monkeypatch)| `[{"role":"user", "content":"massive string"}]` | Old items evicted preserving `_MAX_HISTORY_CHARS` | ✅ Pass |

---

## Module 2: RAG Text Chunker (`app/utils/chunker.py`)
This module normalizes and splits raw PDF text into semantic overlapping chunks for the FAISS vector database.

| Test ID | Function Under Test | Test Scenario | Input / Parameters | Expected Output / Behavior | Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **UT-08** | `chunk_text()` | Normalization Pipeline | `"word-\nhyphen"`, `"multi\n\nline"` | Hyphens joined, newlines collapsed perfectly | ✅ Pass |
| **UT-09** | `chunk_text()` | Strict Sentence Boundary Split | `Text with . ! ? and trailing quotes (".)` | Correctly preserves trailing punctuation | ✅ Pass |
| **UT-10** | `chunk_text()` | Monkeypatched Overlap carry-over | Small chunk override, tiny overlap cap | Start of chunk 2 matches trailing bytes of chunk 1 | ✅ Pass |
| **UT-11** | `chunk_text()` | No-punctuation fallback Regex block | `re.compile()` mocked to yield no endings | Splits strictly on hard mathematical limit | ✅ Pass |
| **UT-12** | `chunk_text()` | Malformed / Empty Sentences | Regex mock yields empty spaces | Safely pruned avoiding blank array vectors | ✅ Pass |
| **UT-13** | `chunk_text()` | Extreme massive iteration sizes | `text = str(x) * 1000000` | Loop terminates smoothly respecting overlap logic | ✅ Pass |

---

## Module 3: API Routing Layer (`app/routes/*.py`)
Validates that API endpoints correctly receive payloads and traverse specific execution paths without mounting database side effects.

| Test ID | Route Path | Test Scenario | Mocked Input / Parameters | Expected Output / Behavior | Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **UT-14** | `POST /upload` | Standard PDF processing | Mocked `UploadFile` (application/pdf) | HTTP `201`, stores vectors in simulated session | ✅ Pass |
| **UT-15** | `POST /upload` | Validation failure triggers | Non-PDF file mock, oversize bytes | HTTP `400` describing bad request constraints | ✅ Pass |
| **UT-16** | `POST /chat` | Missing initialization cache limit | Chat requesting dead `session_id` | HTTP `400` prompting new paper upload required | ✅ Pass |
| **UT-17** | `POST /chat` | Complete integration RAG success | Question map to `semantic_search` mock | HTTP `200`, mapped chunks bound with LLM reply | ✅ Pass |
| **UT-18** | `DELETE /chat` | Session Cleanup protocol | Active `session_id` | Internal mappings reset, indices fully purged | ✅ Pass |
| **UT-19** | `GET /figures` | Hit-cache bypass vs mismatch | Cached objects modified across versions | Graceful invalidation or immediate array return | ✅ Pass |
| **UT-20** | `POST /explain` | Model selection edge cases | `"gemini"`, `"groq"`, `"ollama"` | Correct sub-factory execution logic utilized | ✅ Pass |

---

## Module 4: Services Architecture (`app/services/*.py`)
Verifies individual data-manipulation subsystems process domain variables uniformly.

| Test ID | Function Under Test | Test Scenario | Input / Parameters | Expected Output / Behavior | Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **UT-21** | `extract_text()` | Blank vs rich page yields (`fitz`)| Empty `page` object mock vs rich text | Text yields joined or quietly skipped | ✅ Pass |
| **UT-22** | `create_vector_store()`| Vector embedding dimension tests | `[SentenceTransformer]` mocked bounds | Asserts `faiss.IndexFlatL2` size logic bound | ✅ Pass |
| **UT-23** | `_process_figure_batch`| Asynchronous refinement loop | Mocks returning heuristic failures | Errant objects dropped allowing partial pass | ✅ Pass |
| **UT-24** | `explain()` | Explanatory factory constraints | Prompt bindings injected against JSON schema | Strong Schema typing via Pydantic evaluated | ✅ Pass |

## Testing Environment
- **Framework:** PyTest (`pytest`, `pytest-cov`, `pytest-asyncio`)
- **Mocking Library:** `unittest.mock`
- **Coverage Status:** 100% Statement and Branch Coverage over Utilities, Routes, and Data Services.
- **Python Version:** 3.13+
- **Total Test Count:** 64 explicitly mapped component tests.
