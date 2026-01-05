# Xyron

A production-ready FastAPI application for Restaurant RAG (Retrieval-Augmented Generation) pipeline powered by Cognee. This API provides comprehensive endpoints for managing data, querying knowledge graphs, and managing users/datasets with a beautiful built-in web interface.

**GitHub Repository**: [https://github.com/NoManNayeem/Xyron.git](https://github.com/NoManNayeem/Xyron.git)

## Features

- 🍕 **Chat Interface**: Query the restaurant knowledge graph with multiple search types
- 📁 **Data Management**: Add/remove files and URLs with tracking
- 👥 **User Management**: Create and manage users
- 📊 **Dataset Management**: Create and manage datasets
- 🔍 **Knowledge Graph**: Build and rebuild knowledge graphs
- 📈 **Health Monitoring**: System status and health checks
- 🏗️ **Services Layer**: Clean architecture with separation of concerns
- 🎨 **Web Interface**: Built-in frontend for easy interaction

## Prerequisites

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) package manager
- OpenAI API key (or other LLM provider)
- (Optional) PostgreSQL, Neo4j, ChromaDB, or Qdrant for production databases

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/NoManNayeem/Xyron.git
cd Xyron
```

### 2. Install Dependencies

```bash
uv sync
```

This will install all required dependencies including FastAPI, Cognee, and other packages.

### 3. Configure Environment

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:
- Set your `LLM_API_KEY` (OpenAI API key)
- Configure database providers (defaults to SQLite, LanceDB, and Kuzu for local development)
- Adjust other settings as needed

### 4. Run the Server

```bash
uv run python main.py
```

Or using uvicorn directly:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **Web Interface**: http://localhost:8000 (serves the frontend)
- **API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Web Interface

The application includes a built-in web interface accessible at the root URL. It provides:

- **Chat Tab**: Interactive chat with the knowledge graph
- **Data Tab**: Upload files, add text/URLs, manage data
- **Status Tab**: View system status and health

Simply navigate to http://localhost:8000 in your browser to use the interface.

## API Endpoints

### Health Check

- `GET /health/` - Health check endpoint
- `GET /status` - System status with data counts

### Chat

- `POST /chat/` - Query the knowledge graph (supports multiple search types)
- `GET /chat/query?q=<query>` - Quick query endpoint

### Data Management

- `POST /data/files` - Upload and add files
- `POST /data/files/directory` - Add all files from a directory
- `POST /data/text` - Add raw text
- `POST /data/url` - Add a single URL
- `POST /data/urls` - Add multiple URLs
- `POST /data/urls/file` - Add URLs from JSON file
- `DELETE /data/file` - Remove a file
- `DELETE /data/url` - Remove a URL
- `POST /data/build` - Build knowledge graph
- `POST /data/rebuild` - Rebuild entire knowledge graph from registry
- `GET /data/list` - List all registered data
- `POST /data/reset` - Reset all data (WARNING: deletes everything)

### User Management

- `POST /users/` - Create a new user

### Dataset Management

- `POST /datasets/` - Create a new dataset

## Usage Examples

### Using the Web Interface

1. Navigate to http://localhost:8000
2. Use the **Data** tab to upload files or add URLs
3. Click **Build Knowledge Graph** after adding data
4. Use the **Chat** tab to query your data
5. Check **Status** tab for system information

### Using the API Directly

#### 1. Create a Dataset

```bash
curl -X POST "http://localhost:8000/datasets/" \
  -H "Content-Type: application/json" \
  -d '{"dataset_name": "restaurant"}'
```

#### 2. Upload Files

```bash
curl -X POST "http://localhost:8000/data/files?dataset_name=restaurant" \
  -F "files=@./data_files/menu.txt" \
  -F "files=@./data_files/allergens.pdf"
```

#### 3. Add Text

```bash
curl -X POST "http://localhost:8000/data/text" \
  -H "Content-Type: application/json" \
  -d '{"text": "Margherita Pizza costs $14.99", "dataset_name": "restaurant"}'
```

#### 4. Add URLs

```bash
curl -X POST "http://localhost:8000/data/url" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://en.wikipedia.org/wiki/Pizza", "dataset_name": "restaurant"}'
```

#### 5. Build Knowledge Graph

```bash
curl -X POST "http://localhost:8000/data/build?dataset_name=restaurant"
```

#### 6. Query the Chat

```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{"query": "What pizzas do you have?", "search_type": "GRAPH_COMPLETION"}'
```

#### 7. Quick Query (GET)

```bash
curl "http://localhost:8000/chat/query?q=What%20is%20the%20price%20of%20Tiramisu"
```

#### 8. List All Data

```bash
curl "http://localhost:8000/data/list"
```

#### 9. Check System Status

```bash
curl "http://localhost:8000/status"
```

## Data Registry

The application maintains a `data_registry.json` file (auto-generated) that tracks all added files and URLs. This allows for:
- Tracking what data has been added
- Rebuilding the knowledge graph after deletions
- Managing data lifecycle
- Data persistence across restarts

**Note**: The `data_registry.json` file is automatically generated and should be committed to version control if you want to track your data sources. However, it's included in `.gitignore` by default to keep repositories clean.

## Development

### Running in Development Mode

```bash
uv run python main.py
```

The server will auto-reload on code changes.

### Testing with Swagger UI

Visit http://localhost:8000/docs to interact with the API using the Swagger UI interface.

### Testing with Web Interface

Visit http://localhost:8000 to use the built-in web interface.

## Configuration

See `.env.example` for all available configuration options:

- **LLM Configuration**: OpenAI API key and model settings
- **Relational Database**: SQLite (default) or PostgreSQL
- **Vector Database**: LanceDB (default), ChromaDB, or Qdrant
- **Graph Database**: Kuzu (default) or Neo4j
- **API Settings**: Host, port, dataset name, data directory

### Environment Variables

Key environment variables:

```bash
# LLM
LLM_API_KEY=your-openai-api-key
LLM_PROVIDER=openai
LLM_MODEL=openai/gpt-4o-mini

# Database (choose one per type)
DB_PROVIDER=sqlite  # or postgres
VECTOR_DB_PROVIDER=lancedb  # or chromadb, qdrant
GRAPH_DATABASE_PROVIDER=kuzu  # or neo4j

# API
API_HOST=0.0.0.0
API_PORT=8000
DATASET_NAME=restaurant
DATA_FILES_DIR=./data_files
```

## Project Structure

```
Xyron/
├── main.py                 # Entry point (runs app.main)
├── config.py              # Database configuration with Settings class
├── .env                   # Environment configuration (not in git)
├── .gitignore             # Git ignore rules
├── pyproject.toml         # Project dependencies
├── static/                 # Frontend files
│   ├── index.html         # Main HTML interface
│   ├── style.css          # Styling
│   └── app.js             # Frontend JavaScript
├── app/
│   ├── __init__.py
│   ├── main.py            # FastAPI application
│   ├── models.py          # Pydantic models
│   ├── routers/
│   │   ├── chat.py        # Chat endpoints
│   │   ├── data.py        # Data management endpoints
│   │   ├── users.py       # User management endpoints
│   │   ├── datasets.py    # Dataset management endpoints
│   │   └── health.py      # Health check endpoints
│   ├── services/
│   │   ├── data_service.py    # Data management business logic
│   │   └── chat_service.py    # Chat/search business logic
│   └── utils/
│       └── registry.py    # Data registry management
├── data_files/            # Directory for data files (user data)
├── urls.json              # URLs to scrape (example)
├── data_registry.json     # Auto-generated registry file
└── Examples/              # Example scripts
    └── basic_example.py
```

## Troubleshooting

### Common Issues

1. **Import errors**: Make sure all dependencies are installed with `uv sync`
2. **Database connection errors**: Check your `.env` configuration
3. **LLM API errors**: Verify your API key is set correctly
4. **Port already in use**: Change `API_PORT` in `.env` or stop the conflicting service

### Logs

Check the logs directory for detailed error messages:
- Cognee logs: `.venv/Lib/site-packages/logs/`
- Application logs: Check console output

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT

## Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Powered by [Cognee](https://github.com/topoteretes/cognee)
- Uses [uv](https://github.com/astral-sh/uv) for dependency management
