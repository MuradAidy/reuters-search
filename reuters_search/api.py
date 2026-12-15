from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from typing import Literal

from .search import search_articles
from .autocomplete import autocomplete
from .query import process_query
from .analytics import (
    top_georeferences,
    top_reuters_places,
    temporal_histogram
)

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


@app.get("/autocomplete")
def suggestions(text: str = ""):
    return autocomplete(text)


@app.get("/search")
def search(
    text: str = "",
    time: str = "",
    place: str = "",
    mode: Literal[
        "bm25",
        "bm25_semantic",
        "bm25_time_geo",
        "hybrid"
    ] = "hybrid"
):
    text, date, location = process_query(text, time, place)

    return search_articles(text, date, location, mode=mode)


@app.get("/georeferences")
def georeferences():
    return {
        "extracted": top_georeferences(),
        "reuters": top_reuters_places()
    }


@app.get("/histogram")
def histogram(text: str = "", time: str = "", place: str = ""):
    return temporal_histogram(text, time, place)

web_folder = Path(__file__).parent / "web"

app.mount(
    "/web",
    StaticFiles(directory=web_folder, html=True),
    name="web"
)