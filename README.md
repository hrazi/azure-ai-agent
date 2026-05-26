# Azure AI Agent API

A publicly hosted AI agent API powered by [Azure OpenAI](https://learn.microsoft.com/en-us/azure/ai-services/openai/) and [FastAPI](https://fastapi.tiangolo.com/).

## Features

- **Chat endpoint** — Send messages, get AI-powered responses
- **API key auth** — Simple `X-API-Key` header authentication
- **Health check** — `GET /health` for monitoring
- **Docker ready** — Run locally or deploy to Azure App Service

## Quick Start

### Prerequisites

- Python 3.12+
- An Azure OpenAI resource with a deployed model (e.g., `gpt-4o`)

### Local Development

```bash
# Clone
git clone https://github.com/hrazi/azure-ai-agent.git
cd azure-ai-agent

# Setup
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your Azure OpenAI credentials and API key

# Run
uvicorn src.main:app --reload
```

### Docker

```bash
cp .env.example .env
# Edit .env with your credentials
docker compose up --build
```

The API will be available at `http://localhost:8000`.

## API Usage

### Health Check

```bash
curl http://localhost:8000/health
```

### Chat

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{
    "messages": [
      {"role": "system", "content": "You are a helpful assistant."},
      {"role": "user", "content": "What is Azure OpenAI?"}
    ]
  }'
```

### Interactive Docs

Visit `http://localhost:8000/docs` for the auto-generated Swagger UI.

## Deploy to Azure

```bash
# Provision infrastructure
bash infra/deploy.sh

# Set environment variables (follow the script output)
# Deploy code (follow the script output)
```

## Tests

```bash
pip install -r requirements.txt
pytest tests/
```

## License

MIT
