# Smart Spatio-Temporal Document Retrieval

## Overview

An Information Retrieval course project that implements a search engine over the Reuters-21578 dataset using lexical, semantic, temporal, and geographic retrieval techniques.

## Dataset

**Reuters-21578, Distribution 1.0**

- 21,578 news articles.
- 22 SGML files.
- Published between February and October 1987.

## Technologies

- Python
- Elasticsearch
- Docker
- BeautifulSoup
- spaCy
- Dateparser
- GeoNamesCache
- Sentence Transformers
- FastAPI
- HTML, CSS and JavaScript
- Leaflet and Chart.js

## Project Structure

```text
reuters-search/
├── config/
│   ├── country_centroids.csv
│   ├── country_centroids.LICENSE
│   └── index.json
├── data/
├── docs/
├── evaluation/
├── reuters_search/
│   ├── extractors/
│   │   ├── geographic.py
│   │   └── temporal.py
│   ├── web/
│   │   ├── index.html
│   │   ├── script.js
│   │   └── style.css
│   ├── analytics.py
│   ├── api.py
│   ├── autocomplete.py
│   ├── embeddings.py
│   ├── enrich.py
│   ├── indexer.py
│   ├── parser.py
│   ├── query.py
│   └── search.py
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Install Dependencies

Python 3.10 or later and Docker are required.

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_lg
```

### 2. Prepare the Dataset

Download Reuters-21578, Distribution 1.0, and place the 22 SGML files inside the `data/` directory.

### 3. Start Elasticsearch

```bash
docker compose up -d
```

Elasticsearch is available at:

http://localhost:9200

### 4. Parse the Collection

```bash
python -m reuters_search.parser
```

### 5. Enrich the Articles

```bash
python -m reuters_search.enrich
```

Generated file:

```text
data/enriched/reuters.jsonl
```

### 6. Index the Articles

```bash
python -m reuters_search.indexer --index reuters
```

To rebuild an existing index:

```bash
python -m reuters_search.indexer --index reuters --recreate
```

The `--recreate` option deletes the existing index before rebuilding it.

### 7. Run the Application

```bash
python -m uvicorn reuters_search.api:app --reload
```

- Web Interface: http://localhost:8000/web/
- API Documentation: http://localhost:8000/docs

## Task 1 — Collection Parsing

- Parse SGML files and extract article metadata.
- Normalize publication dates.
- Handle missing fields and invalid characters.

| Metric | Count |
|---|---:|
| Files processed | 22 |
| Total articles | 21,578 |
| Missing titles | 737 |
| Missing bodies | 2,535 |
| Missing datelines | 2,535 |

## Task 2 — Temporal and Geographic Extraction

- Extract and normalize temporal expressions.
- Handle relative dates and date ranges.
- Extract geographic entities using spaCy.
- Convert place names into geographic coordinates.
- Resolve ambiguous city names using country context.

All 21,578 articles were processed and saved in JSONL format.

## Task 3 — Elasticsearch Mapping and Settings

The index configuration is defined in `config/index.json`.

- Custom content analyzer with English stemming and stop-word removal.
- Edge N-gram analyzer for title autocomplete.
- Nested fields for authors and extracted expressions.
- Date and geographic point fields.
- 384-dimensional dense vectors with cosine similarity.

## Task 4 — Document Indexing

- Bulk indexing with a configured batch size of 500.
- Semantic embeddings using `all-MiniLM-L6-v2`.
- Geographic point selection based on dateline, article content, and Reuters place labels.
- Support for index recreation and failure logging.

| Metric | Count |
|---|---:|
| Indexed articles | 21,578 |
| Failed articles | 0 |
| Articles with embeddings | 21,578 |
| Articles with geographic points | 19,183 |

## Task 5 — Search Engine and Analytics

### Search Features

- Title autocomplete with typo tolerance.
- BM25 lexical search.
- Semantic similarity search.
- Temporal and geographic scoring.
- Hybrid search.
- Geographic aggregation and interactive map.
- Daily article histogram with text, time, and place filtering.

### Ranking Configuration

| Parameter | Value |
|---|---:|
| Title boost | 3 |
| Semantic weight | 10 |
| Temporal weight | 15 |
| Geographic weight | 15 |
| Temporal scale | 7 days |
| Geographic scale | 500 km |

### Search Variants

| Mode | Signals |
|---|---|
| `bm25` | Lexical |
| `bm25_semantic` | Lexical and semantic |
| `bm25_time_geo` | Lexical, temporal and geographic |
| `hybrid` | All four signals |

### API Endpoints

| Endpoint | Description |
|---|---|
| `/autocomplete` | Title suggestions |
| `/search` | Ranked article retrieval |
| `/georeferences` | Geographic statistics |
| `/histogram` | Daily article distribution |
| `/web/` | Search interface |
| `/docs` | API documentation |

## Task 6 — Evaluation

The evaluation includes:

- Geographic extraction evaluation on 500 randomly selected articles.
- Temporal extraction evaluation on 50 articles.
- Retrieval evaluation using 15 test queries.
- Top-20 result pooling across four search variants.
- Relevance judgments and error analysis.

### Geographic Evaluation

| Metric | Result |
|---|---:|
| Precision | 0.6622 |
| Recall | 0.4231 |
| F1-score | 0.5163 |

These are the originally reported geographic results (TP=245, FP=125, FN=334). A later run on another machine returned TP=246, FP=126, FN=333: precision 0.6613, recall 0.4249, and F1 0.5174. The earlier machine's environment and input fingerprints are unavailable, so the small discrepancy is an unresolved reproducibility limitation; its exact cause has not been established.

### Temporal Evaluation

| Metric | Result |
|---|---:|
| Evaluated articles | 50 |
| Expected expressions | 113 |
| Detected expressions | 68 |
| Correct normalizations | 50 |
| Detection recall | 0.6018 |
| Normalization accuracy | 0.7353 |
| Overall correctness | 0.4425 |

### Retrieval Evaluation

| Search Mode | P@10 | MAP | nDCG@10 |
|---|---:|---:|---:|
| BM25 | 0.8333 | 0.6234 | 0.5614 |
| BM25 + Semantic | 0.8333 | 0.6284 | 0.5691 |
| BM25 + Time + Geo | 0.9133 | 0.7126 | 0.7162 |
| Hybrid | 0.9133 | 0.7157 | 0.7126 |

These retrieval metrics are based on the saved, manually reviewed evaluation snapshot in `evaluation/rankings.csv` and `evaluation/judgments_annotated.csv`. They use pooled judgments and rankings truncated at 20 results, rather than exhaustive collection judgments. Equal-score results can appear in a different order in a live index, so these figures describe the saved snapshot and are not a guarantee of identical live rankings.

The hybrid search achieved the highest MAP and shared the highest Precision@10 on that snapshot. Temporal and geographic search achieved the highest nDCG@10. Temporal annotations and retrieval relevance judgments were reviewed manually with AI assistance.

### Running the Evaluation

Once the evaluation scripts and annotated CSV files are available:

```bash
python -m evaluation.geographic_eval
python -m evaluation.temporal_metrics
python -m evaluation.retrieval_metrics
```

## Limitations

- Geographic ambiguity and historical country names.
- Incomplete geographic coverage.
- `New York` is detected but unresolved because the city lookup uses the canonical name `New York City`. Q15 therefore has no geographic scoring signal.
- `Georgia` resolves to the country even in an explicit U.S. context; U.S. state disambiguation is not implemented.
- Incorrect normalization of some temporal expressions.
- Ranking limitations for ambiguous and location-specific queries.
- Internet access is required for initial model downloads and external map and chart resources.

## Project Roadmap

- [x] Task 1 — Collection Parsing
- [x] Task 2 — Temporal and Geographic Extraction
- [x] Task 3 — Elasticsearch Mapping and Settings
- [x] Task 4 — Document Indexing
- [x] Task 5 — Search Engine and Analytics
- [x] Task 6 — Evaluation Implementation and Error Analysis
- [x] Final Human Validation

## Team

- **Murad Hisham Aydi** — Student ID: 12429903
- **Mohammad Nael Daragmeh** — Student ID: 12429816

## Academic Information

- **Course:** Information Retrieval
- **Instructor:** Dr. Hamed Abdelhaq
- **Semester:** Fall 2026–2027

This project was developed for academic purposes. AI-assisted development and annotation tools were used during implementation and evaluation.
