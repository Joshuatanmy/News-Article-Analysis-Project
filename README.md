# News-Scraper

An architecture blueprint for a modular news ingestion, storage, retrieval, and visualization pipeline. Nothing is built or hosted yet—this repository currently captures the target layout, ingestion strategy, and planned Docker workflow (including backend hosting) as in-scope milestones for later implementation.

## Project Aim

Ingest articles from a curated list of news publishers daily, normalize and store them in MongoDB, and support filtering, keyword/semantic search, cited retrieval, and visual analysis.

## Frontend Folder Note: `public/` vs. `src/`

Both folders live inside `frontend/`, not at the repository root:

- **`frontend/public/`**: Static files copied directly into the build output and served by URL (e.g., `favicon.ico`, `robots.txt`, or static images referenced as `/logo.png`). They bypass Vite bundling.
- **`frontend/src/`**: The bulk of the frontend—React components, API client calls, state/hooks, and stylesheets that Vite compiles and bundles.

## Architecture & Project Structure

The planned design separates HTTP routing, out-of-band ingestion, storage/vectorization, and UI rendering:

- **Frontend (`frontend/`)**: Vite + React app (`public/` for static assets; `src/` for components like `ScraperTrigger` and `DataDisplayTable` plus API clients).
- **Backend API (`backend/`)**: FastAPI routes (`routers/`) act as thin controllers, delegating work to `services/` (RSS parsing, scraping orchestration, normalization, embeddings, RAG) and `db/` (MongoDB client).
- **Scraping Layer (`articles/` or Scrapy project)**: Dedicated spiders, middlewares, and pipelines kept separate from API handlers.
- **Ingestion Flow**: RSS/Atom feeds (`feedparser`) act as the primary out-of-band ingestion path, with Scrapy HTML scraping as a fallback when feeds are missing or incomplete.

```text
.
├── docker-compose.yml            # Planned multi-service setup (in scope, not yet deployed)
├── frontend/
│   ├── Dockerfile                # Multi-stage build (Vite -> Nginx)
│   ├── public/                   # Static files served verbatim (e.g., favicon.ico)
│   └── src/
│       └── components/
│           ├── ScraperTrigger.jsx
│           └── DataDisplayTable.jsx
├── backend/
│   ├── Dockerfile                # FastAPI + worker image
│   ├── main.py
│   ├── routers/
│   ├── services/
│   └── db/
└── articles/                     # Scrapy spiders, middleware, and pipelines

```

## Docker Workflow (In Scope, Deferred)

Containerizing and hosting the backend alongside the frontend remains part of the project scope, staged for after the core pipeline works locally:

1. **Frontend container (`frontend/Dockerfile`)**: Multi-stage build—Node compiles `dist/` with `npm ci` and `npm run build`, then Nginx serves the static bundle (including SPA fallback routing).
2. **Backend container (`backend/Dockerfile`)**: Python runtime running FastAPI (`uvicorn`) and supporting out-of-band RSS/Scrapy jobs.
3. **Database service (`mongo`)**: MongoDB container with a persistent volume (`mongo_data`) for documents and vectors.
4. **Orchestration (`docker-compose.yml`)**: Connects `frontend`, `backend`, and `mongo` on an internal network while keeping secrets and database URIs out of `VITE_*` build arguments.
5. **Background ingestion**: Run scheduled RSS/Scrapy passes as separate jobs or workers rather than inside synchronous API requests.

## Current Scope

* **Ingestion**: Primary RSS/Atom feed ingestion with Scrapy HTML scraping fallback.
* **Normalization & Enrichment**: Standardize fields (title, link, publication date, summary/body, tags/categories) and generate vector embeddings.
* **Storage**: Persist articles and vectors in MongoDB.
* **API & Retrieval**: FastAPI endpoints for job triggers, keyword/topic filtering, and RAG retrieval.
* **Visualizations**: Vite + React views for browsing ingested articles and metrics.
* **Containerized Hosting (Deferred Milestone)**: Docker & Docker Compose setup for serving the frontend and hosting the FastAPI backend + MongoDB stack.

## Tech Stack

* **Ingestion & Scraping**: `feedparser` (RSS/Atom), Scrapy
* **Database**: MongoDB (documents + vector search/embeddings)
* **Backend API**: FastAPI (Python)
* **Frontend**: Vite + React
* **Containers (In Scope)**: Docker & Docker Compose (Nginx for static frontend serving, containerized FastAPI backend)
* **AI / Retrieval**: Embeddings + LLM-backed RAG

## Future Expansion

* **Topic Classification**: Map articles to categories using embeddings and classifiers (starting with zero-shot LLM labeling, then supervised models on labeled history).
* **Visibility / Traffic Prediction**: Train ML models to estimate reach or engagement from keywords, topics, timing, and publisher features.
* **Comment Sentiment Analysis**: Score reader comments where available to track sentiment trends by topic.

## Author

Joshua Tan Meng Yuan — `joshuatanmy@gmail.com`

## References & Tutorials

* [RealPython — Web Scraping with Scrapy and MongoDB (Writing a Spider)](https://realpython.com/web-scraping-with-scrapy-and-mongodb/#write-a-scrapy-spider)
* [RealPython — Web Scraping with Scrapy and MongoDB (Pagination & Following URLs)](https://realpython.com/web-scraping-with-scrapy-and-mongodb/#handle-pagination-and-follow-urls)
* [RealPython — Intro to Web Scraping](https://realpython.com/python-web-scraping-practical-introduction/)

