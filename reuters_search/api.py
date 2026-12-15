from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .search import search_articles, MODES

app = FastAPI(title="Reuters Search Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def home():
    return {"message": "Reuters Search API"}


@app.get("/search")
def search(
    text: str = "",
    date: str = "",
    lat: float = None,
    lon: float = None,
    mode: str = "hybrid",
    size: int = 10
):
    if mode not in MODES:
        raise HTTPException(
            status_code=400,
            detail="Invalid search mode"
        )

    if size < 1 or size > 100:
        raise HTTPException(
            status_code=400,
            detail="Size must be between 1 and 100"
        )

    location = None

    if lat is not None and lon is not None:
        location = {"lat": lat, "lon": lon}

    results = search_articles(
        text=text,
        date=date or None,
        location=location,
        mode=mode,
        size=size
    )

    return {
        "count": len(results),
        "results": results
    }