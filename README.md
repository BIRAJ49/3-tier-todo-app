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
