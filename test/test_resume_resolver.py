"""
Unit tests for ResumeResolver ABC and LocalResumeResolver.

TDD: These tests define the contract for the ResumeResolver abstraction.
They will FAIL until services/resume_resolver.py is implemented.
"""
import pytest
from pathlib import Path

FIXTURES_DIR = Path(__file__).parent / "fixtures"


class TestLocalResumeResolver:
    """Tests for LocalResumeResolver (Phase 1 — local file lookup)."""

    def test_returns_path_for_existing_resume(self, tmp_path):
        """Given a valid resume_id with a PDF on disk, returns the file path."""
        # Arrange: create data/{resume_id}/resume.pdf
        resume_dir = tmp_path / "john"
        resume_dir.mkdir()
        resume_file = resume_dir / "resume.pdf"
        resume_file.write_bytes(b"%PDF-1.4 test")

        from src.ezResume.services.resume_resolver import LocalResumeResolver

        resolver = LocalResumeResolver(data_dir=str(tmp_path))

        # Act
        path = resolver.get_resume_path("john")

        # Assert
        assert Path(path).exists()
        assert path == str(resume_file)

    def test_raises_for_nonexistent_resume(self, tmp_path):
        """Given a resume_id with no matching directory, raises FileNotFoundError."""
        from src.ezResume.services.resume_resolver import LocalResumeResolver

        resolver = LocalResumeResolver(data_dir=str(tmp_path))

        with pytest.raises(FileNotFoundError):
            resolver.get_resume_path("nonexistent")

    def test_raises_for_missing_pdf_in_directory(self, tmp_path):
        """Given a resume_id directory that exists but has no resume.pdf, raises FileNotFoundError."""
        (tmp_path / "empty-dir").mkdir()

        from src.ezResume.services.resume_resolver import LocalResumeResolver

        resolver = LocalResumeResolver(data_dir=str(tmp_path))

        with pytest.raises(FileNotFoundError):
            resolver.get_resume_path("empty-dir")
