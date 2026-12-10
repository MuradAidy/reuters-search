# Smart Spatio-Temporal Document Retrieval

## Overview

Information Retrieval course project that aims to build a search engine over the Reuters-21578 dataset using lexical, semantic, temporal, and geographic retrieval techniques.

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

## Project Structure

```text
reuters-search/
├── config/
├── data/
├── docs/
├── evaluation/
├── reuters_search/
│   ├── extractors/
│   ├── web/
│   ├── api.py
│   ├── embeddings.py
│   ├── enrich.py
│   ├── indexer.py
│   ├── parser.py
│   └── search.py
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Place the Reuters-21578 SGML files inside the `data/` directory.

## Task 1 — Collection Parsing

The parser reads the Reuters SGML files and converts each article into a structured Python dictionary.

### Features

- SGML parsing using BeautifulSoup.
- Latin-1 encoding support.
- Data cleaning and HTML entity decoding.
- Article metadata extraction.
- Publication date normalization.
- Missing field handling.
- Support for BRIEF and UNPROC articles.

### Execution

```bash
python -m reuters_search.parser
```

### Expected Parsing Results

| Metric | Count |
|---|---:|
| Files processed | 22 |
| Total articles | 21,578 |
| Missing titles | 737 |
| Missing bodies | 2,535 |
| Missing datelines | 2,535 |

## Project Roadmap

- [x] Task 1 — Collection Parsing and Data Cleaning
- [ ] Task 2 — Temporal and Geographic Extraction
- [ ] Task 3 — Elasticsearch Mapping and Settings
- [ ] Task 4 — Document Indexing
- [ ] Task 5 — Query Processing and Analytics
- [ ] Task 6 — Evaluation and Error Analysis

## Team

- **Murad Hisham Aydi** — Student ID: 12429903
- **Mohammad Nael Daragmeh** — Student ID: 12429816

## Project Status

Task 1 has been implemented. The next phase is temporal and geographic extraction.

## Academic Information

- **Course:** Information Retrieval
- **Instructor:** Dr. Hamed Abdelhaq
- **Semester:** Fall 2026–2027