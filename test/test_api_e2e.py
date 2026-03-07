"""
E2E API tests for POST /api/interview/generate with resume_id.

TDD: These tests define the target API contract.
They will FAIL until the implementation is updated to accept resume_id in the request body.

Corresponds to the manual tests in api-test.http.
"""
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def mock_app():
    """Create a FastAPI test client with external services mocked."""
    with patch("langchain_google_genai.GoogleGenerativeAIEmbeddings", MagicMock()), \
         patch("langchain_google_genai.ChatGoogleGenerativeAI", MagicMock()), \
         patch.dict("os.environ", {"GOOGLE_API_KEY": "test-key", "ALLOWED_ORIGINS": "http://localhost:3000"}):

        import importlib
        import src.ezResume.services.ResumeToInterviewScript as ris_module
        import src.ezResume.services.dependencies as deps_module
        import src.ezResume.main as main_module
        importlib.reload(ris_module)
        importlib.reload(deps_module)
        importlib.reload(main_module)
        yield TestClient(main_module.app)


class TestGenerateWithResumeId:
    """Tests for POST /api/interview/generate with resume_id in body."""

    def test_generate_with_resume_id(self, mock_app):
        """POST with valid resume_id returns success."""
        fake_answer = "I am a software engineer with 5 years of experience..."

        with patch("src.ezResume.main.ResumeProcessor") as mock_processor_cls, \
             patch("src.ezResume.main.llm_builder") as mock_llm_builder:

            mock_processor_cls.return_value.process.return_value = MagicMock()
            mock_llm_builder.build_and_invoke_chain.return_value = {"answer": fake_answer}

            response = mock_app.post(
                "/api/interview/generate",
                json={"resume_id": "john"},
            )

            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "success"
            assert data["result"] == fake_answer

    def test_generate_resume_not_found(self, mock_app):
        """POST with nonexistent resume_id returns 404."""
        response = mock_app.post(
            "/api/interview/generate",
            json={"resume_id": "nonexistent"},
        )
        assert response.status_code == 404

    def test_generate_missing_resume_id(self, mock_app):
        """POST without resume_id returns 422."""
        response = mock_app.post(
            "/api/interview/generate",
            json={},
        )
        assert response.status_code == 422

    def test_generate_error_in_pipeline(self, mock_app):
        """POST where RAG pipeline raises returns error response."""
        with patch("src.ezResume.main.ResumeProcessor") as mock_processor_cls, \
             patch("src.ezResume.main.llm_builder") as mock_llm_builder:

            mock_processor_cls.return_value.process.return_value = MagicMock()
            mock_llm_builder.build_and_invoke_chain.side_effect = RuntimeError("LLM service unavailable")

            response = mock_app.post(
                "/api/interview/generate",
                json={"resume_id": "john"},
            )

            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "error"
            assert "LLM service unavailable" in data["message"]

    def test_get_not_allowed(self, mock_app):
        """GET on the generate endpoint returns 405."""
        response = mock_app.get("/api/interview/generate")
        assert response.status_code == 405

    def test_cors_allowed_origin(self, mock_app):
        """CORS allows configured origin."""
        response = mock_app.options(
            "/api/interview/generate",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
            },
        )
        assert response.headers.get("access-control-allow-origin") == "http://localhost:3000"

    def test_cors_disallowed_origin(self, mock_app):
        """CORS blocks unconfigured origin."""
        response = mock_app.options(
            "/api/interview/generate",
            headers={
                "Origin": "http://evil.com",
                "Access-Control-Request-Method": "POST",
            },
        )
        assert response.headers.get("access-control-allow-origin") is None
