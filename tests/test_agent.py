from unittest.mock import MagicMock, patch
from src.agent.openai_client import create_client, chat
from src.config import Settings


def make_settings():
    return Settings(
        azure_openai_endpoint="https://test.openai.azure.com/",
        azure_openai_api_key="test-key",
        azure_openai_deployment="gpt-4o",
        azure_openai_api_version="2024-06-01",
        api_key="test-api-key",
    )


@patch("src.agent.openai_client.AzureOpenAI")
def test_create_client(mock_azure):
    settings = make_settings()
    client = create_client(settings)
    mock_azure.assert_called_once_with(
        azure_endpoint=settings.azure_openai_endpoint,
        api_key=settings.azure_openai_api_key,
        api_version=settings.azure_openai_api_version,
    )


@patch("src.agent.openai_client.AzureOpenAI")
def test_chat(mock_azure_cls):
    mock_client = MagicMock()
    mock_choice = MagicMock()
    mock_choice.finish_reason = "stop"
    mock_choice.message.content = "test reply"
    mock_choice.message.tool_calls = None
    mock_client.chat.completions.create.return_value.choices = [mock_choice]

    result = chat(mock_client, "gpt-4o", [{"role": "user", "content": "hi"}])
    assert result == "test reply"
    mock_client.chat.completions.create.assert_called_once()
