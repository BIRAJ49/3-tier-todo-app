# 3-Tier Todo Application

This project is a simple 3-tier web application with:

- `frontend`: React presentation layer
- `backend`: Flask REST API application layer
- `database`: PostgreSQL schema for the data layer

## Project Structure

```text
3-tier-app/
├── backend/
│   ├── .env.example
│   ├── app.py
│   ├── db.py
│   └── requirements.txt
├── database/
│   └── schema.sql
├── frontend/
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── styles.css
│   └── vite.config.js
├── docker-compose.yml
└── .gitignore
```

## Architecture

1. The React frontend sends HTTP requests to the Flask backend.
2. The Flask backend validates input, handles errors, and talks to PostgreSQL.
3. PostgreSQL stores todo items in the `items` table.

## Local Run

### 1. Start PostgreSQL

Use Docker Compose to run the database:

```bash
docker compose up -d db
```

This uses the schema in [database/schema.sql](/Users/biraj49/k8s/3-tier-app/database/schema.sql) during first startup.

### 2. Run the Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

The backend runs on `http://localhost:5000`.

### 3. Run the Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

The frontend runs on `http://localhost:5173`.

## API Endpoints

- `GET /items` fetch all items
- `POST /items` create a new item

### Sample Request

```bash
curl -X POST http://localhost:5000/items \
  -H "Content-Type: application/json" \
  -d '{"title":"Buy groceries","description":"Milk, bread, eggs"}'
```

### Sample Response

```json
{
  "message": "Item created successfully",
  "item": {
    "id": 1,
    "title": "Buy groceries",
    "description": "Milk, bread, eggs",
    "created_at": "2026-03-19T18:15:00.000000+00:00"
  }
}
```

## GitHub Actions CI/CD

This repo now includes a GitHub Actions workflow at [.github/workflows/ci-cd.yml](/Users/biraj49/k8s/3-tier-app/.github/workflows/ci-cd.yml).

### What it does

- On every pull request to `main`, it:
  - builds the frontend with `npm run build`
  - runs backend API tests against a temporary PostgreSQL service
  - builds both Docker images to catch Dockerfile issues
- On every push to `main`, it does the same CI checks and then:
  - pushes `todo-backend` and `todo-frontend` images to Docker Hub
  - tags each image as `latest` and `sha-<commit-sha>`
  - deploys the Kubernetes manifests in `k8s/` if a kubeconfig secret is configured

### GitHub secrets you need

- `DOCKERHUB_USERNAME`: your Docker Hub username
- `DOCKERHUB_TOKEN`: a Docker Hub access token with permission to push images
- `KUBE_CONFIG`: optional raw kubeconfig content for your Kubernetes cluster

If `DOCKERHUB_USERNAME` or `DOCKERHUB_TOKEN` is missing, the workflow skips image publishing.

If `KUBE_CONFIG` is missing, the workflow skips the Kubernetes deploy step.

### What you need to do

1. Push this repository to GitHub.
2. In GitHub, go to `Settings > Secrets and variables > Actions`.
3. Add `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN`.
4. Add `KUBE_CONFIG` if you want automatic deployment after image publish.
5. Make sure your default deployment branch is `main`.
6. Push to `main` or open a pull request targeting `main`.

### Deployment behavior

The deploy job applies the manifests in `k8s/` and then updates the running deployments to:

- `<DOCKERHUB_USERNAME>/todo-backend:sha-<commit-sha>`
- `<DOCKERHUB_USERNAME>/todo-frontend:sha-<commit-sha>`

That means your cluster will always roll forward to the exact image built from the commit that triggered the workflow.
