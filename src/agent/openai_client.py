from openai import AzureOpenAI
from src.config import Settings


def create_client(settings: Settings) -> AzureOpenAI:
    return AzureOpenAI(
        azure_endpoint=settings.azure_openai_endpoint,
        api_key=settings.azure_openai_api_key,
        api_version=settings.azure_openai_api_version,
    )


def chat(client: AzureOpenAI, deployment: str, messages: list[dict]) -> str:
    response = client.chat.completions.create(
        model=deployment,
        messages=messages,
    )
    return response.choices[0].message.content
