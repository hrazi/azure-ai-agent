import json
import time
from openai import AzureOpenAI, RateLimitError
from src.config import Settings
from src.agent.web_fetch import fetch_webpage

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "fetch_webpage",
            "description": "Fetch the content of a web page given its URL. Use this to look up information from websites the user asks about.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "The full URL to fetch (e.g. https://hrazi.com)",
                    }
                },
                "required": ["url"],
            },
        },
    }
]

SYSTEM_PROMPT = (
    "You are a helpful AI assistant with the ability to fetch live data from websites. "
    "When a user asks about information on a website, use the fetch_webpage tool to "
    "retrieve the content, then answer based on what you find. "
    "Be concise and cite your sources."
)

TOOL_DISPATCH = {
    "fetch_webpage": lambda args: fetch_webpage(args["url"]),
}


def create_client(settings: Settings) -> AzureOpenAI:
    return AzureOpenAI(
        azure_endpoint=settings.azure_openai_endpoint,
        api_key=settings.azure_openai_api_key,
        api_version=settings.azure_openai_api_version,
    )


def chat(client: AzureOpenAI, deployment: str, messages: list[dict], max_tool_rounds: int = 5) -> str:
    # Inject system prompt if not already present
    if not messages or messages[0].get("role") != "system":
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages

    for _ in range(max_tool_rounds):
        for attempt in range(3):
            try:
                response = client.chat.completions.create(
                    model=deployment,
                    messages=messages,
                    tools=TOOLS,
                )
                break
            except RateLimitError:
                if attempt < 2:
                    time.sleep(2 ** attempt)
                else:
                    raise
        choice = response.choices[0]

        if choice.finish_reason == "tool_calls" and choice.message.tool_calls:
            # Append the assistant message with tool calls
            messages.append(choice.message.model_dump())

            for tool_call in choice.message.tool_calls:
                fn_name = tool_call.function.name
                fn_args = json.loads(tool_call.function.arguments)
                handler = TOOL_DISPATCH.get(fn_name)
                result = handler(fn_args) if handler else f"Unknown tool: {fn_name}"
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result,
                })
        else:
            return choice.message.content

    return response.choices[0].message.content
