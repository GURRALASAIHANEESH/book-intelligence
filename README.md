# Book Intelligence Platform

A full-stack AI-powered book discovery and question-answering platform built for the Document Intelligence Platform internship assignment.

## Architecture

- **Backend**: Django REST Framework (Python 3.12) on port 8001
- **Database**: MySQL 8.0 (metadata) + ChromaDB 0.5.23 (vector store)
- **Queue**: Celery 5.3.6 + Redis (async AI processing)
- **AI**: OpenAI GPT-4o-mini for summarization, genre classification, and RAG
- **Embeddings**: sentence-transformers all-MiniLM-L6-v2 (384-dim)
- **Frontend**: Next.js 14 (App Router) + TypeScript + Tailwind CSS v3

## Features

- Automated scraping of books from books.toscrape.com using Selenium
- AI-generated genre classification and book summaries via OpenAI
- RAG pipeline: semantic chunking, vector embeddings, ChromaDB similarity search
- Contextual question-answering with source citations
- Embedding-based book recommendations
- Async Celery background processing for all AI tasks
- Response caching to avoid redundant OpenAI calls
- Chat history persistence per session
- Responsive UI with dark mode, search, genre filter, pagination

## Screenshots

> Add 3-4 screenshots here after running the application.
> Suggested: Dashboard, Book Detail page, Q&A page, Dark mode view.

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Django 4.2, Django REST Framework |
| Task Queue | Celery 5.3.6, Redis |
| Metadata DB | MySQL 8.0 (Docker) |
| Vector DB | ChromaDB 0.5.23 |
| Embeddings | sentence-transformers all-MiniLM-L6-v2 |
| LLM | OpenAI GPT-4o-mini |
| Scraping | Selenium, webdriver-manager |
| Frontend | Next.js 14, TypeScript, Tailwind CSS v3 |

## Prerequisites

- Python 3.12
- Node.js 18+
- Docker Desktop (for MySQL and Redis)
- Google Chrome (for Selenium scraper)
- OpenAI API key

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/GURRALASAIHANEESH/book-intelligence.git
```markdown
# Book Intelligence Platform

A full-stack AI-powered book discovery and question-answering platform built for the Document Intelligence Platform internship assignment.

## Architecture

- **Backend**: Django REST Framework (Python 3.12) on port 8001
- **Database**: MySQL 8.0 (metadata) + ChromaDB 0.5.23 (vector store)
- **Queue**: Celery 5.3.6 + Redis (async AI processing)
- **AI**: OpenAI GPT-4o-mini for summarization, genre classification, and RAG
- **Embeddings**: sentence-transformers all-MiniLM-L6-v2 (384-dim)
- **Frontend**: Next.js 14 (App Router) + TypeScript + Tailwind CSS v3

## Features

- Automated scraping of books from books.toscrape.com using Selenium
- AI-generated genre classification and book summaries via OpenAI
- RAG pipeline: semantic chunking, vector embeddings, ChromaDB similarity search
- Contextual question-answering with source citations
- Embedding-based book recommendations
- Async Celery background processing for all AI tasks
- Response caching to avoid redundant OpenAI calls
- Chat history persistence per session
- Responsive UI with dark mode, search, genre filter, pagination

## Screenshots

### Dashboard — Light Mode
![Dashboard Light](docs/dashboard-light.png)

### Dashboard — Dark Mode
![Dashboard Dark](docs/dashboard-dark.png)

### Book Detail with AI Summary & Recommendations
![Book Detail](docs/book-detail-1.png)
![Book Detail](docs/book-detail-2.png)

### Q&A Interface with Source Citations
![Q&A](docs/qa-page.png)

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Django 4.2, Django REST Framework |
| Task Queue | Celery 5.3.6, Redis |
| Metadata DB | MySQL 8.0 (Docker) |
| Vector DB | ChromaDB 0.5.23 |
| Embeddings | sentence-transformers all-MiniLM-L6-v2 |
| LLM | OpenAI GPT-4o-mini |
| Scraping | Selenium, webdriver-manager |
| Frontend | Next.js 14, TypeScript, Tailwind CSS v3 |

## Prerequisites

- Python 3.12
- Node.js 18+
- Docker Desktop (for MySQL and Redis)
- Google Chrome (for Selenium scraper)
- OpenAI API key

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/GURRALASAIHANEESH/book-intelligence.git
cd book-intelligence
```

### 2. Start Docker services

```bash
docker run -d --name book_mysql \
  -e MYSQL_ROOT_PASSWORD=root \
  -e MYSQL_DATABASE=book_intelligence \
  -e MYSQL_USER=bookuser \
  -e MYSQL_PASSWORD=bookpassword \
  -p 3306:3306 mysql:8.0

docker run -d --name book_redis -p 6379:6379 redis:7-alpine
```

### 3. Backend setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8001
```

### 4. Start Celery worker (separate terminal)

```bash
cd backend
venv\Scripts\activate
celery -A config.celery worker -P solo -l info
```

### 5. Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:3002](http://localhost:3002)

### 6. Environment variables

Create `backend/.env`:

```env
SECRET_KEY=your-django-secret-key
DEBUG=True
DB_NAME=book_intelligence
DB_USER=bookuser
DB_PASSWORD=bookpassword
DB_HOST=localhost
DB_PORT=3306
OPENAI_API_KEY=your-openai-api-key
REDIS_URL=redis://localhost:6379/0
```

## API Documentation

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/v1/books/ | List all books (search, genre, pagination) |
| GET | /api/v1/books/{id}/ | Book detail with AI summary |
| GET | /api/v1/books/{id}/recommendations/ | Embedding-based similar books |
| POST | /api/v1/books/scrape/ | Trigger async scrape job |
| POST | /api/v1/rag/query/ | RAG question-answering with citations |
| GET | /api/v1/tasks/{task_id}/ | Poll Celery task status |
| GET | /api/v1/health/ | Health check |

### Example: Scrape books

```bash
curl -X POST http://localhost:8001/api/v1/books/scrape/ \
  -H "Content-Type: application/json" \
  -d '{"max_pages": 2}'
```

### Example: RAG query

```bash
curl -X POST http://localhost:8001/api/v1/rag/query/ \
  -H "Content-Type: application/json" \
  -d '{"question": "What thriller books are available?", "top_k": 3}'
```

Response:

```json
{
  "question": "What thriller books are available?",
  "answer": "The available thriller books include...",
  "sources": [
    {
      "book_id": 3,
      "book_title": "Behind Closed Doors",
      "chunk_text": "...",
      "similarity_score": 0.512
    }
  ],
  "from_cache": false,
  "model_used": "openai/gpt-4o-mini"
}
```

## Sample Questions and Answers

**Q: What thriller books are available?**  
A: Behind Closed Doors by B.A. Paris is a psychological thriller... In a Dark, Dark Wood by Ruth Ware follows Nora who receives an unexpected invitation...

**Q: Tell me about A Light in the Attic**  
A: A Light in the Attic is a celebrated collection of poetry and drawings by Shel Silverstein, known for its humor and creativity...

**Q: Which books deal with history?**  
A: Maude (1883-1993) covers a woman who grew up with the country... The Coming Woman chronicles the life of Victoria Woodhull...

**Q: What is Sophie's World about?**  
A: Sophie's World is a page-turning novel that is also an exploration of the great philosophical concepts of Western thought. The story follows fourteen-year-old Sophie...

## Bonus Features Implemented

- Response caching (RagCache model) — avoids redundant OpenAI calls
- Embedding-based similarity search for recommendations
- Async Celery background processing for scraping and AI tasks
- Multi-page scraping pipeline (configurable max_pages)
- Skeleton loading states on the frontend
- Dark mode with system preference detection
- Chat history persistence (ChatHistory model)

## Project Structure

```
├── backend
│   ├── apps
│   │   ├── books/          # Domain model + CRUD
│   │   ├── rag/            # AI pipeline
│   │   └── scraper/        # Data ingestion
│   ├── config
│   │   ├── settings/
│   │   │   ├── base.py
│   │   │   ├── development.py
│   │   │   └── production.py
│   │   ├── celery.py
│   │   └── urls.py
│   ├── manage.py
│   └── requirements.txt
├── frontend
│   ├── app/
│   │   ├── books/[id]/
│   │   ├── qa/
│   │   └── page.tsx
│   ├── components/
│   └── lib/
├── docker-compose.yml
└── README.md
```

## License

MIT
```