## OpenSearch Product Search Demo

### Overview
This project demonstrates product search and typeahead suggestions backed by OpenSearch, with a simple Flask UI.

- **Flask app**: `app.py` serves a minimal UI (`templates/index.html`) and two JSON APIs: `GET /search` and `GET /suggest`.
- **Search backend**: Queries OpenSearch for full‑text matches and prefix suggestions using functions in `demo.py`.
- **Indexing utilities**:
  - `main.py`: indexes products from a local JSON file `ab_product.json` into OpenSearch index `abpd_products`.
  - `main1.py`: reads products from PostgreSQL table `abpd_products` and indexes them into OpenSearch index `abpd_products_db`.
  - `search_demo.py`: a CLI example targeting a different index (`agribegri-products`); useful as reference but not used by the Flask app.

### Features
- **Full‑text search** across product fields (boosting name) with fuzziness and prefix handling.
- **Typeahead suggestions** using `match_phrase_prefix` on product names.
- **Simple web UI** with debounced search, inline results, and clickable suggestions.

## Architecture
- **Flask (`app.py`)**
  - Route `GET /` renders `templates/index.html`.
  - Route `GET /search?q=...` calls `demo.search_products` and returns JSON list of product documents.
  - Route `GET /suggest?q=...&size=8` calls `demo.suggest_product_names` and returns JSON list of name strings.
- **Search logic (`demo.py`)**
  - Connects to OpenSearch at `https://localhost:9200` using basic auth `admin/admin` with SSL verification disabled (self‑signed dev).
  - Default index: `abpd_products_db` (adjust as needed).
  - Search uses a `multi_match` across `abpd_name^3`, `abpd_name_variation`, `abpd_descri`, `abpd_product_tags` with `fuzziness: AUTO` and `prefix_length: 1`.
  - Suggestions query via `match_phrase_prefix` on `abpd_name` and returns unique names up to `size`.
- **Indexers**
  - `main.py` (JSON → OpenSearch):
    - Creates `abpd_products` if missing.
    - Loads `ab_product.json`, fixes invalid date `0000-00-00` to `null`, and indexes by `abpd_id`.
  - `main1.py` (Postgres → OpenSearch):
    - Connects to Postgres (`products` DB) and reads columns: `abpd_id, abpd_name, abpd_descri, abpd_qty, abpd_price` from table `abpd_products`.
    - Creates `abpd_products_db` if missing and indexes each row by `abpd_id`.

## Prerequisites
- Python 3.13 (matching the provided `venv`) or compatible 3.10+
- OpenSearch running locally with security enabled (HTTPS on 9200) and default dev credentials `admin/admin`.
- Optional: PostgreSQL with a `products` database and table `abpd_products` for `main1.py`.

### Python dependencies
See `requirements.txt`:
- `opensearch-py==2.7.1`
- `flask==2.3.3`
- `urllib3==2.0.5`
- `psycopg2`

Install with:
```bash
pip install -r requirements.txt
```

## Setup
### 1) Start OpenSearch (dev)
Ensure OpenSearch is reachable at `https://localhost:9200` with user `admin` and password `admin`. If using a self‑signed certificate, the code already disables certificate verification for local development.

Example health check:
```bash
curl -k -u admin:admin https://localhost:9200
```

### 2) (Option A) Index data from JSON
- Place your product file at `ab_product.json` (included sample exists).
- Run the indexer:
```bash
python main.py
```
- This creates/uses index `abpd_products`.

### 2) (Option B) Index data from PostgreSQL
- Ensure Postgres is running and accessible with:
  - host: `localhost`, port: `5432`
  - database: `products`
  - user: `postgres`, password: `admin`
- Verify table `abpd_products` exists with columns:
  - `abpd_id` (primary key or unique), `abpd_name`, `abpd_descri`, `abpd_qty`, `abpd_price`
- Run the indexer:
```bash
python main1.py
```
- This creates/uses index `abpd_products_db`.

### 3) Configure search index used by the app
By default, the Flask app’s backend (`demo.py`) is pointed at `abpd_products_db`:
- To use the JSON‑indexed data (`abpd_products`), change `INDEX_NAME` in `demo.py` accordingly.

```startLine:endLine:demo.py
# INDEX_NAME = "abpd_products"
INDEX_NAME = "abpd_products_db"
```

## Run the Flask app
Start the server:
```bash
python app.py
```
Open `http://127.0.0.1:5000/` in your browser.

## API
### GET /search
- **Query params**: `q` (string; required)
- **Response**: JSON array of product documents from OpenSearch
- **Example**:
```bash
curl "http://127.0.0.1:5000/search?q=tractor"
```

### GET /suggest
- **Query params**: `q` (string; required), `size` (int; default 8)
- **Response**: JSON array of product name strings
- **Example**:
```bash
curl "http://127.0.0.1:5000/suggest?q=tra&size=8"
```

## Frontend behavior
`templates/index.html` implements:
- Debounced input (200 ms) that calls both `/suggest` and `/search`.
- Suggestion list appears below the input; clicking a suggestion sets the input and triggers a search.
- Results render name, price with unit, and image (`abpd_image`). Ensure documents contain these fields for best display.

## Data assumptions
Product documents commonly include fields used by search or UI:
- Search: `abpd_name`, `abpd_name_variation`, `abpd_descri`, `abpd_product_tags`
- UI: `abpd_name`, `abpd_price`, `abpd_unit`, `abpd_image`
Adjust queries/UI if your dataset uses different names.

## Notes on indices and samples
- `main.py` writes to `abpd_products`.
- `main1.py` writes to `abpd_products_db`.
- `demo.py` (used by the app) defaults to `abpd_products_db`. Align these as needed.
- `search_demo.py` targets `agribegri-products`; it’s a standalone CLI example and not wired to the Flask UI.

## Configuration
Credentials and endpoints are currently hardcoded for local development:
- Host: `localhost:9200`, Protocol: HTTPS, User: `admin`, Pass: `admin`, `verify_certs=False`.
For production, parameterize these via environment variables and enable proper TLS verification.

## Troubleshooting
- "Max retries exceeded" or connection errors:
  - Confirm OpenSearch is running and reachable at `https://localhost:9200`.
  - Use `curl -k -u admin:admin https://localhost:9200` to verify.
- SSL / certificate errors:
  - Dev code sets `verify_certs=False`. For strict environments, configure CA certs and set `verify_certs=True`.
- No results in UI:
  - Confirm the index name in `demo.py` matches where you loaded data.
  - Inspect indexed count from the indexer logs.
  - Try a broader query and check OpenSearch directly using Dev Tools or curl.
- Duplicate or odd suggestions:
  - Suggestion logic deduplicates case‑insensitive names; ensure data has consistent `abpd_name` values.

## Security
- This demo uses basic auth with default credentials and disabled TLS verification for convenience. Do not use as‑is in production.

## License
No license specified. Add one if needed.
