import os
import subprocess
import pytest

"""
Mutation Testing Suite
======================
This suite physically modifies the source code (injects 'mutants') and then runs 
the unit tests in a subprocess to ensure the unit tests FAIL. 

If the unit tests fail, the mutant is considered "KILLED" (Pass).
If the unit tests pass despite the broken code, the mutant "SURVIVED" (Fail).

This proves the robustness of the existing test suite.
"""

def run_subprocess_tests(test_file: str) -> int:
    """Run pytest on a specific file in a subprocess and return the exit code."""
    # Using python -m pytest to ensure it runs in the current venv
    result = subprocess.run(
        [os.sys.executable, "-m", "pytest", test_file],
        capture_output=True,
        text=True
    )
    return result.returncode

def apply_mutation(filepath: str, original: str, mutated: str) -> str:
    """Finds original text, replaces with mutated text, returns the entire original file content."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    
    if original not in content:
        raise ValueError(f"Original text '{original}' not found in {filepath}")
        
    new_content = content.replace(original, mutated)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(new_content)
        
    return content

def restore_file(filepath: str, original_content: str):
    """Restores the file to its original state."""
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(original_content)

# -------------------------------------------------------------------------
# Fixtures
# -------------------------------------------------------------------------

@pytest.fixture
def chunker_path():
    """Path to the chunker utility."""
    return os.path.join(os.path.dirname(__file__), "..", "app", "utils", "chunker.py")

@pytest.fixture
def llm_utils_path():
    """Path to the LLM utilities."""
    return os.path.join(os.path.dirname(__file__), "..", "app", "services", "llm", "llm_utils.py")

@pytest.fixture
def chat_routes_path():
    """Path to the chat routes."""
    return os.path.join(os.path.dirname(__file__), "..", "app", "routes", "chat_routes.py")

@pytest.fixture
def embedding_service_path():
    """Path to the embedding service."""
    return os.path.join(os.path.dirname(__file__), "..", "app", "services", "embedding.py")

# -------------------------------------------------------------------------
# Mutation Tests
# -------------------------------------------------------------------------

def test_mutation_chunker_guard(chunker_path):
    """
    Mutant 1: Logical Guard Mutation
    Change 'if not text or not text.strip():' to 'if text and text.strip():'
    """
    original_code = "if not text or not text.strip():"
    mutated_code = "if text and text.strip():"
    
    # 1. Apply Mutation
    original_content = apply_mutation(chunker_path, original_code, mutated_code)
    try:
        # 2. Run Test Suite
        exit_code = run_subprocess_tests("tests/test_chunker.py")
        
        # 3. Assert Mutant is KILLED (Exit code != 0 means tests failed)
        assert exit_code != 0, "MUTANT SURVIVED! The test suite did not catch the 'if text:' mutation."
    finally:
        # 4. Restore Original Code
        restore_file(chunker_path, original_content)

def test_mutation_llm_history_limit(llm_utils_path):
    """
    Mutant 2: Relational Operator Mutation
    Change strictly greater than (>) to less-than (<)
    """
    original_code = "if budget + len(line) > _MAX_HISTORY_CHARS:"
    mutated_code = "if budget + len(line) < _MAX_HISTORY_CHARS:"
    
    original_content = apply_mutation(llm_utils_path, original_code, mutated_code)
    try:
        exit_code = run_subprocess_tests("tests/test_llm_utils.py")
        assert exit_code != 0, "MUTANT SURVIVED! The test suite did not catch the '<' logic inversion."
    finally:
        restore_file(llm_utils_path, original_content)

def test_mutation_llm_intent(llm_utils_path):
    """
    Mutant 3: Constant/String Mutation
    Sabotage the return value of an intent block.
    """
    original_code = 'return "general"'
    mutated_code = 'return "detailed"'
    
    original_content = apply_mutation(llm_utils_path, original_code, mutated_code)
    try:
        exit_code = run_subprocess_tests("tests/test_llm_utils.py")
        assert exit_code != 0, "MUTANT SURVIVED! The test suite did not catch the wrong intent return string."
    finally:
        restore_file(llm_utils_path, original_content)

def test_mutation_equivalent_mutant(llm_utils_path):
    """
    Mutant 4: Equivalent Mutant
    Change reversed(history) to history[::-1]. 
    Because they do the exact same thing, the test suite SHOULD pass.
    """
    original_code = "for msg in reversed(history):"
    mutated_code = "for msg in history[::-1]:"
    
    original_content = apply_mutation(llm_utils_path, original_code, mutated_code)
    try:
        exit_code = run_subprocess_tests("tests/test_llm_utils.py")
        # Assert Mutant SURVIVED (Exit code == 0 means tests passed)
        assert exit_code == 0, "EQUIVALENT MUTANT FAILED! This should have survived."
    finally:
        restore_file(llm_utils_path, original_content)

def test_mutation_route_constant(chat_routes_path):
    """
    Mutant 5: Constant Mutation in Route
    Change chunks_used=0 to chunks_used=1 in casual response.
    """
    original_code = "return ChatResponse(answer=reply, session_id=session_id, chunks_used=0)"
    mutated_code = "return ChatResponse(answer=reply, session_id=session_id, chunks_used=1)"
    
    original_content = apply_mutation(chat_routes_path, original_code, mutated_code)
    try:
        exit_code = run_subprocess_tests("tests/test_routes.py")
        assert exit_code != 0, "MUTANT SURVIVED! The route test did not catch the modified chunks_used value."
    finally:
        restore_file(chat_routes_path, original_content)

def test_mutation_service_dimension(embedding_service_path):
    """
    Mutant 6: Service Dimension Mutation (Equivalent/Gap)
    Change dimension calculation to dimension + 1. 
    Because the mock in our unit test doesn't assert the exact dimension passed, this SHOULD survive.
    """
    original_code = "dimension = embeddings.shape[1]"
    mutated_code = "dimension = embeddings.shape[1] + 1"
    
    original_content = apply_mutation(embedding_service_path, original_code, mutated_code)
    try:
        exit_code = run_subprocess_tests("tests/test_services.py")
        assert exit_code == 0, "SERVICE MUTANT FAILED! This should have survived due to loose mocking."
    finally:
        restore_file(embedding_service_path, original_content)
