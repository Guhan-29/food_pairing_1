from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
import json
import difflib

app = FastAPI(title="Food Pairing API", version="1.0.0")

# --- CORS (relax for MVP; tighten later) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Load dataset & build lookup ---
DATA_PATH = Path(__file__).parent / "data" / "food_pairing.json"
with DATA_PATH.open("r", encoding="utf-8") as f:
    food_data = json.load(f)

pairing_lookup = {}
foods_catalog = []  # for discovery endpoint

for item in food_data:
    logged = item["logged_food_item"]
    pairing = item["ai_suggested_pairing"]
    food_id = logged["food_id"]
    food_name = logged["food_name"].strip()
    # index by id and by lowercase name
    pairing_lookup[food_id.lower()] = pairing
    pairing_lookup[food_name.lower()] = pairing
    foods_catalog.append({
        "food_id": food_id,
        "food_name": food_name,
        "key_nutrients": logged.get("key_nutrients", [])
    })

class SuggestRequest(BaseModel):
    food: str  # accept food name or id (case-insensitive)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/foods")
def list_foods():
    """Quick catalog to help clients know valid inputs."""
    return {"count": len(foods_catalog), "foods": foods_catalog}

@app.post("/suggest")
def suggest(req: SuggestRequest):
    key = req.food.strip().lower()
    # exact match first
    if key in pairing_lookup:
        return {
            "query": req.food,
            "match_type": "exact",
            "suggested_pairing": pairing_lookup[key]
        }
    # fuzzy fallback across known keys (ids + names)
    keys = list(pairing_lookup.keys())
    close = difflib.get_close_matches(key, keys, n=1, cutoff=0.75)
    if close:
        best = close[0]
        return {
            "query": req.food,
            "match_type": "fuzzy",
            "matched_key": best,
            "suggested_pairing": pairing_lookup[best]
        }
    raise HTTPException(status_code=404, detail=f"No pairing found for '{req.food}'")

@app.get("/")
def root():
    return {"message": "Food Pairing API. See /docs for Swagger UI."}
