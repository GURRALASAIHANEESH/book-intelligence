# Book Intelligence Platform

A full-stack AI-powered book discovery and question-answering platform built for the Document Intelligence Platform internship assignment.

## Architecture

- **Backend**: Django REST Framework (Python 3.12) on port 8001
- **Database**: MySQL 8.0 (metadata) + ChromaDB 0.5.23 (vector store)
- **Queue**: Celery 5.3.6 + Redis (async AI processing)
- **AI**: OpenAI GPT-4o-mini for summarization, genre classification, and RAG
- **Embeddings**: sentence-transformers all-MiniLM-L6-v2 (384-dim)
- **Frontend**: Next.js 14 (App Router) + TypeScript + Tailwind CSS v3

## Screenshots

### Dashboard — Light Mode
![Dashboard Light](docs/dashboard-light.png)

### Dashboard — Dark Mode
![Dashboard Dark](docs/dashboard-dark.png)

### Book Detail with AI Summary & Recommendations
![Book Detail 1](docs/book-detail-1.png)
![Book Detail 2](docs/book-detail-2.png)

### Q&A Interface with Source Citations
![Q&A](docs/qa-page.png)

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
git clone https://github.com/GURRALASAIHANEESH/book-intelligence.git
cd book-intelligence



### 2. Start Docker services
docker run -d --name book_mysql -e MYSQL_ROOT_PASSWORD=root -e MYSQL_DATABASE=book_intelligence -e MYSQL_USER=bookuser -e MYSQL_PASSWORD=bookpassword -p 3306:3306 mysql:8.0

docker run -d --name book_redis -p 6379:6379 redis:7-alpine



### 3. Backend setup
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8001



### 4. Start Celery worker (separate terminal)
celery -A config.celery worker -P solo -l info



### 5. Frontend setup
cd frontend
npm install
npm run dev


Open http://localhost:3002

### 6. Environment variables

Create backend/.env:
SECRET_KEY=your-django-secret-key
DEBUG=True
DB_NAME=book_intelligence
DB_USER=bookuser
DB_PASSWORD=bookpassword
DB_HOST=localhost
DB_PORT=3306
OPENAI_API_KEY=your-openai-api-key
REDIS_URL=redis://localhost:6379/0


## API Documentation

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/v1/books/ | List all books |
| GET | /api/v1/books/{id}/ | Book detail with AI summary |
| GET | /api/v1/books/{id}/recommendations/ | Similar books |
| POST | /api/v1/books/scrape/ | Trigger scrape job |
| POST | /api/v1/rag/query/ | RAG question-answering |
| GET | /api/v1/tasks/{task_id}/ | Task status |

## Sample Q&A

**Q: What thriller books are available?**
A: Behind Closed Doors by B.A. Paris is a psychological thriller... In a Dark, Dark Wood by Ruth Ware follows Nora...

**Q: What is Sophie's World about?**
A: Sophie's World follows fourteen-year-old Sophie as she receives mysterious letters prompting her to explore philosophical history from Socrates to Sartre...

**Q: Tell me about Sapiens**
A: Sapiens by Yuval Noah Harari begins 70,000 years ago and examines human evolution, the rise of empires, and the future of humanity...

## Bonus Features

- Response caching — avoids redundant OpenAI calls
- Embedding-based similarity search for recommendations
- Async Celery background processing
- Multi-page scraping pipeline
- Skeleton loading states
- Dark mode with system preference detection
- Chat history persistence