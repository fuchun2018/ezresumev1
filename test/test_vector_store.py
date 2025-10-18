import unittest
import pytest
from unittest.mock import patch, MagicMock
from src.ezResume.services.ResumeToInterviewScript import VectorStore, Config

@pytest.fixture
def mock_config():
    return Config(model_name="test-model")

@patch("langchain_google_genai.GoogleGenerativeAIEmbeddings")
def test_init_embeddings(mock_google_embeddings, mock_config):
    # Arrange
    mock_embeddings_instance = MagicMock()
    mock_google_embeddings.return_value = mock_embeddings_instance

    # Act
    vector_store = VectorStore(mock_config)

    # Assert
    mock_google_embeddings.assert_called_once_with(model="test-model")
    assert vector_store.embeddings == mock_embeddings_instance

