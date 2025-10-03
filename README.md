# Food Pairing API (Rule-based, FastAPI)

Simple rule-based API that returns a curated pairing for a given food name or ID.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
# Visit http://127.0.0.1:8000/docs
```

Example request:
```bash
curl -X POST http://127.0.0.1:8000/suggest   -H "Content-Type: application/json"   -d '{"food":"Spinach"}'
```

## Deploy to Render

1. Push this folder to a GitHub repo.
2. Create a new **Web Service** on Render and connect the repo.
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Open the service URL and visit `/docs`.
