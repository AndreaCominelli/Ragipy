# RagiPY - Your self-hostable PDF Search

A downloadable, self-hostable Single Page Application (React + FastAPI) that lets you search for information inside your own uploaded PDFs.

## Privacy

**Your PDF files are not uploaded to any cloud storage.** Each PDF is copied and converted to JSON in a dedicated folder, accessible to the server, on the machine running the application.

**The text extracted from your documents does leave that machine**, because processing relies on external APIs:

| Service | Used for | What it receives |
|---|---|---|
| Voyage AI | Embeddings and reranking | Document text and your questions |
| Anthropic (default model) | Generating answers | Your questions and the relevant document text |
| Qdrant | Vector database | Stays local when `QDRANT_HOST=localhost` |

A local model replaces Anthropic for answer generation only: **Voyage AI still receives your text.** Do not upload documents that you are not allowed to share with these providers.

If you host the application on a remote server, uploaded files are stored on that server, not on the browser user's computer.

## Requirements

- [Node.js](https://nodejs.org/) and npm
- [uv](https://docs.astral.sh/uv/)
- [Docker](https://www.docker.com/), to run Qdrant and optional local models
- An Anthropic API key
- A Voyage AI API key

## Installation

# Install directly on localhost

From the repository root:

```bash
bash install.sh
```

## Configuration

Create the two files below. Do not commit them to the repository.

### `backend/.env`

```dotenv
# Claude model used to generate answers
ANTHROPIC_MODEL=claude-haiku-5-5
# Secret key for the Anthropic API
ANTHROPIC_API_KEY=your-anthropic-key

# Secret key for the Voyage AI API
VOYAGE_API_KEY=your-voyage-key
# Embedding model: turns text into vectors for semantic search
VOYAGE_MODEL=voyage-3.5
# Reranking model: reorders search results by relevance
RERANK_MODEL=rerank-2.5

# Host of the Qdrant vector database
QDRANT_HOST=localhost
# Port of the Qdrant HTTP API
QDRANT_PORT=6333

# Qdrant collection where document vectors are stored
COLLECTION_NAME=rag-papers-py
```

### `frontend/.env`

```dotenv
# Port of the React dev server
PORT=3000

# Protocol used to reach the backend
REACT_APP_API_PROTOCOL=http
# Host of the backend
REACT_APP_API_HOST=localhost
# Port of the backend
REACT_APP_API_PORT=8000
```

Start Qdrant first:

```bash
docker run -d -p 6333:6333 -v qdrant_storage:/qdrant/storage qdrant/qdrant
```

Then start the application:

```bash
cd ragipy
bash dev.sh
```

- Application: http://localhost:3000
- API: http://localhost:8000
- API docs: http://localhost:8000/docs

Press `Ctrl+C` to stop everything.

# Install on Docker

### WARNING:
make sure you have Docker installed and running on your host.

## Configuration

Create the .env file in the backend directory and populate it with the
environment variables listed below.

### `backend/.env`

```dotenv
# Claude model used to generate answers
ANTHROPIC_MODEL=claude-haiku-5-5
# Secret key for the Anthropic API
ANTHROPIC_API_KEY=your-anthropic-key

# Secret key for the Voyage AI API
VOYAGE_API_KEY=your-voyage-key
# Embedding model: turns text into vectors for semantic search
VOYAGE_MODEL=voyage-3.5
# Reranking model: reorders search results by relevance
RERANK_MODEL=rerank-2.5

# Host of the Qdrant vector database
QDRANT_HOST=localhost
# Port of the Qdrant HTTP API
QDRANT_PORT=6333

# Qdrant collection where document vectors are stored
COLLECTION_NAME=rag-papers-py
```

## Build images and run containers

Builded images are shipped with the repository. Run the `docker-compose.yml` file in a terminal
```bash
cd ragipy
docker compose -f docker-compose.yml up
```
Finally, navigate to `http://localhost:3000` to start querying the application.

## Local models

Local models are supported only when run with [Docker Model Runner](https://docs.docker.com/ai/model-runner/).

1. Enable Model Runner with TCP access (Docker Desktop):

   ```bash
   docker desktop enable model-runner --tcp 12434
   ```

2. Pull a model, for example:

   ```bash
   docker model pull ai/smollm2
   ```

3. Configure the application to use that model. The OpenAI-compatible endpoint, reachable from the host machine, is `http://localhost:12434/engines`.

   > **To be completed:** describe where the model is selected in this project (environment variable, config file, or UI).

Downloading a model requires an internet connection; answer quality and speed depend on the model and your hardware.

## Project structure

```
.
├── frontend/    # React SPA
├── backend/     # FastAPI API
├── install.sh   # installs dependencies
└── dev.sh       # starts frontend and backend
```
