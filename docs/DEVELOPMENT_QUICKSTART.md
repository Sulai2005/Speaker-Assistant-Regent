# Development Quickstart

## Backend (FastAPI)

```bash
cd regent/backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Frontend (Next.js)

```bash
cd regent/frontend
npm install
npm run dev
```

Open **http://localhost:3000**. No `.env` file or API keys are required for Demo Mode.

## Running Tests

```bash
cd regent/backend
pytest
```
