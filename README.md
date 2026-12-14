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
- spaCy
- Dateparser
- GeoNamesCache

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

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_lg
```

Place the Reuters-21578 SGML files inside the `data/` directory.

## Task 1 — Collection Parsing

- Parse SGML files using BeautifulSoup.
- Extract article content and metadata.
- Normalize publication dates.
- Handle missing fields and invalid characters.

### Execution

```bash
python -m reuters_search.parser
```

### Results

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
- Convert place names into coordinates using offline geocoding.
- Resolve ambiguous city names using country context.
- Combine temporal and geographic results into enriched articles.

### Execution

```bash
python -m reuters_search.enrich
```

### Output

```text
data/enriched/reuters.jsonl
```

### Results

| Metric | Count |
|---|---:|
| Processed articles | 21,578 |
| Unique article IDs | 21,578 |
| Articles with enrichment fields | 21,578 |

All articles were successfully processed, and sample temporal and geographic extraction tests passed.

Geographic coverage and ambiguity resolution have limitations that will be evaluated in Task 6.

## Project Roadmap

- [x] Task 1 — Collection Parsing and Data Cleaning
- [x] Task 2 — Temporal and Geographic Extraction
- [ ] Task 3 — Elasticsearch Mapping and Settings
- [ ] Task 4 — Document Indexing
- [ ] Task 5 — Query Processing and Analytics
- [ ] Task 6 — Evaluation and Error Analysis

## Team

- **Murad Hisham Aydi** — Student ID: 12429903
- **Mohammad Nael Daragmeh** — Student ID: 12429816

## Project Status

Tasks 1 and 2 have been implemented and validated. The next phase is Elasticsearch mapping and configuration.

## Academic Information

- **Course:** Information Retrieval
- **Instructor:** Dr. Hamed Abdelhaq
- **Semester:** Fall 2026–2027

## Task 3 — Elasticsearch Mapping and Settings

`config/index.json` defines the Reuters index mapping and the analyzers for
article content and title autocomplete. Start Elasticsearch with Docker Compose.
The default host port is `9200`. If that port is already in use, set
`ELASTICSEARCH_PORT` before starting the service.

```powershell
$env:ELASTICSEARCH_PORT = '9201'
docker compose -p reuters-task3-mohammad up -d elasticsearch
(Invoke-RestMethod 'http://127.0.0.1:9201').version.number
Invoke-RestMethod 'http://127.0.0.1:9201/_cluster/health' |
    Select-Object status, number_of_nodes
```

The Task 3 check returned Elasticsearch `9.5.7`, `green` status, and one node.
Both analyzers were checked with `_analyze` on a temporary index:

| Field | Test input | Observed tokens |
| --- | --- | --- |
| `content` | `Showers continued throughout the week in <b>Bahia</b>` | `shower continu throughout week bahia` |
| `title.autocomplete` | `Cocoa` | `coc coco cocoa` |

## Task 4 — Document Indexing

Complete the setup and enrichment steps first. The indexer reads
`data/enriched/reuters.jsonl`, selects a representative geopoint when available,
generates a 384-dimensional embedding, and sends documents to Elasticsearch in
batches. Use a new index name for each run. The indexer stops at index creation
if the name already exists.

Run a five-article check first. The commands below use Elasticsearch on `9200`.
If your service is running on `9201`, change `$esUrl` accordingly.

```powershell
$esUrl = 'http://127.0.0.1:9200'
$testIndex = 'reuters-task4-test-' + (Get-Date -Format 'yyyyMMddHHmmss')
python -m reuters_search.indexer --url $esUrl --index $testIndex --limit 5
(Invoke-RestMethod "$esUrl/$testIndex/_count").count
```

Run the full collection with a separate index name:

```powershell
$fullIndex = 'reuters-task4-full-' + (Get-Date -Format 'yyyyMMddHHmmss')
python -m reuters_search.indexer --url $esUrl --index $fullIndex
(Invoke-RestMethod "$esUrl/$fullIndex/_count").count
```

| Run on Elasticsearch 9.5.1 | Indexed | Failed | Elasticsearch `_count` |
| --- | ---: | ---: | ---: |
| Five-article check | 5 | 0 | 5 |
| Full Reuters collection | 21,578 | 0 | 21,578 |
