# AgentforAnalytics

**A local-first conversational business intelligence platform powered by LLMs, DuckDB and A2UI.**

AgentforAnalytics enables users to explore structured business data using natural language. Inspired by Databricks AI/BI Genie, it combines semantic context, text-to-SQL generation, validated read-only query execution and interactive analytics in a single application, without requiring a paid cloud analytics platform or LLM API.

## Features

- Natural-language analytics using local Ollama models.
- CSV, Parquet, JSON and Excel ingestion into DuckDB.
- Semantic definitions for tables, relationships, metrics and business rules.
- Verified SQL examples to ground model responses.
- Structured LLM responses with clarification and unsupported-question handling.
- SQLGlot-based SQL validation and bounded, read-only execution.
- FastAPI REST endpoints and a React conversational interface.
- A2UI v1.0 dashboard with native refresh actions.
- LLM-recommended KPI, table, bar, line and pie visualizations using Recharts (latest implementation; local build verification pending).
- Query transparency through generated SQL, assumptions, warnings and execution timings.

## Architecture

```mermaid
flowchart TD
    U[User] --> F[React + Vite]
    F --> A[FastAPI]
    A --> O[Analytics orchestrator]
    O --> C[Context builder]
    S[Semantic YAML and verified queries] --> C
    D[(DuckDB)] --> C
    C --> L[Ollama local LLM]
    L --> V[SQLGlot validator]
    V --> E[Read-only SQL executor]
    E --> D
    E --> R[Structured analytics response]
    R --> F
    F --> H[Visualization resolver and Recharts]
    A --> P[A2UI dashboard messages]
    P --> F
    F -->|Native refresh action| A
    X[Raw data files] --> I[Batch ingestion]
    I --> D
```

The agent generates SQL and recommends a visualization; it does not generate executable frontend code or invent chart values. Actual chart data comes from DuckDB. The current chat visualization layer uses React and Recharts; the overview dashboard uses native A2UI. A custom A2UI chart catalog is planned.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite, CSS |
| Agent-driven UI | A2UI v1.0, @a2ui/react, @a2ui/web_core, @a2ui/markdown-it |
| Visualization | Recharts |
| Backend | Python, FastAPI, Uvicorn, Pydantic |
| Local inference | Ollama, Llama 3.2 1B (development model) |
| Analytics warehouse | DuckDB |
| Data ingestion | pandas, PyArrow, openpyxl |
| Semantic layer | YAML, PyYAML |
| SQL validation | SQLGlot |
| HTTP client | httpx |
| Testing | unittest, FastAPI TestClient |

## Dataset

The demonstration uses the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), a historical dataset of orders, customers, products, sellers, payments, reviews and delivery information. Obtain the dataset separately and follow its licensing terms.

| Table | Purpose |
|---|---|
| customers | Customer identifiers and locations |
| orders | Order status and timestamps |
| order_items | Products, sellers, prices and freight |
| order_payments | Payment methods and amounts |
| order_reviews | Customer review scores |
| products | Product attributes and categories |
| sellers | Seller identifiers and locations |
| geolocation | ZIP-code location records |
| category_translation | Portuguese-to-English category mapping |

Previously verified snapshot metrics:

| Metric | Value |
|---|---:|
| Unique customers | 96,096 |
| Orders | 99,441 |
| Products | 32,951 |
| Total payment value | R$ 16,008,872.12 |

These are historical snapshot values, not live business metrics. Total payment value is not necessarily recognized revenue. Product sales are calculated separately from freight. Distinct customer counts use `customer_unique_id`, and joins must respect table grain to avoid double counting.

## Project structure

```text
AgentforAnalytics/
├── backend/
│   ├── main.py
│   ├── api/
│   │   ├── analytics_routes.py
│   │   └── test_analytics_routes.py
│   ├── a2ui_service/
│   │   ├── surfaces.py
│   │   └── actions.py
│   ├── data_service/
│   │   ├── connection.py
│   │   ├── ingestion.py
│   │   ├── batch_ingestion.py
│   │   ├── schema_service.py
│   │   ├── query_service.py
│   │   └── analytics_service.py
│   ├── semantic_service/
│   │   ├── semantic_model.yaml
│   │   ├── semantic_service.py
│   │   ├── integrity_service.py
│   │   ├── verified_queries.yaml
│   │   └── verified_query_service.py
│   ├── llm_service/
│   │   ├── config.py
│   │   ├── ollama_client.py
│   │   ├── context_builder.py
│   │   ├── prompts.py
│   │   ├── models.py
│   │   └── sql_generator.py
│   ├── sql_service/
│   │   ├── models.py
│   │   ├── sql_validator.py
│   │   ├── sql_executor.py
│   │   ├── sql_service.py
│   │   ├── test_validator.py
│   │   ├── test_executor.py
│   │   └── test_service.py
│   └── .env                  # Local configuration
├── frontend/
│   ├── src/
│   │   ├── a2ui/A2UIRenderer.tsx
│   │   ├── components/
│   │   │   ├── AnalyticsChat.tsx
│   │   │   ├── AnalyticsChat.css
│   │   │   ├── AnalyticsResult.tsx
│   │   │   └── AnalyticsChart.tsx
│   │   ├── services/analyticsApi.ts
│   │   ├── types/analytics.ts
│   │   ├── utils/visualizationResolver.ts
│   │   ├── App.tsx
│   │   └── App.css
│   ├── package.json
│   └── .env
├── data/
│   ├── raw/
│   └── warehouse/analytics.duckdb
└── README.md
```

The tree shows the principal modules from the implementation plan; package initializers, generated files and optional directories are omitted.

## Getting started

### Prerequisites

- Git, Python 3.10+ (a supported recent Python version recommended).
- Node.js and npm compatible with the project's Vite version.
- [Ollama](https://ollama.com/download).
- The Olist CSV files.

Commands below use Windows PowerShell from the project root. Obtain the repository source before running them.

### 1. Set up the backend

```powershell
cd backend
python -m venv virenv
.\virenv\Scripts\Activate.ps1
pip install fastapi uvicorn pydantic python-dotenv duckdb pandas pyarrow openpyxl pyyaml httpx sqlglot
```

If a maintained `requirements.txt` exists, prefer `pip install -r requirements.txt`. The project also explored the Python A2UI SDK, but the current backend constructs protocol messages directly.

Create `backend/.env`:

```dotenv
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:1b
OLLAMA_TIMEOUT=180
OLLAMA_TEMPERATURE=0.0
OLLAMA_CONTEXT_LENGTH=8192
ENABLE_DIRECT_SQL_API=false
```

### 2. Prepare the local model

```powershell
ollama pull llama3.2:1b
ollama list
```

Ensure the Ollama service is running. If it is not already running, use `ollama serve` in a separate terminal. The model only needs to be downloaded once. Use the exact installed model name in `.env` if the health check reports a name mismatch. A larger compatible coding model can be configured later depending on available hardware.

### 3. Ingest the dataset

From the repository root, place the nine original Olist CSV files in `data/raw/`:

```text
olist_customers_dataset.csv
olist_geolocation_dataset.csv
olist_order_items_dataset.csv
olist_order_payments_dataset.csv
olist_order_reviews_dataset.csv
olist_orders_dataset.csv
olist_products_dataset.csv
olist_sellers_dataset.csv
product_category_name_translation.csv
```

From the activated backend terminal:

```powershell
python -m data_service.batch_ingestion
```

The ingestion pipeline creates `data/warehouse/analytics.duckdb`. Stop the application before re-ingesting; ingestion replaces the corresponding tables.

### 4. Start the backend

```powershell
uvicorn main:app --reload
```

- API: http://127.0.0.1:8000
- Swagger documentation: http://127.0.0.1:8000/docs
- Analytics health: http://127.0.0.1:8000/api/analytics/health

### 5. Start the frontend

Open another terminal from the repository root:

```powershell
cd frontend
npm install
npm install recharts
```

If the dependency is already recorded in `package.json`, the second install is unnecessary. Create `frontend/.env`:

```dotenv
VITE_API_URL=http://127.0.0.1:8000
```

```powershell
npm run build
npm run dev
```

Open http://localhost:5173. Keep Ollama and FastAPI running. The backend CORS configuration allows this frontend origin.

## Usage

1. Open the application and check the analytics connection status.
2. Inspect the A2UI data overview or refresh its metrics.
3. Enter a business question in the chat.
4. Inspect the returned KPI, table or recommended chart.
5. Expand the generated SQL and warnings to verify the analytical logic.

| Example question | Expected presentation |
|---|---|
| How many unique customers do we have? | KPI |
| How many orders are there? | KPI |
| Show the top five customer states by unique customers. | Bar chart |
| Show monthly product sales for delivered orders in 2017. | Line chart |
| Show total payment value by payment method as a pie chart. | Pie chart |
| List 10 products with their IDs and category names. | Table |
| What is our revenue? | Clarification |
| What is our current inventory? | Unsupported question |

Visualization choices depend on the model and result shape. Incompatible chart data falls back to a table. Ask independent questions until conversational context is implemented.

## API reference

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Backend health |
| GET | `/api/analytics/health` | Database and model availability |
| POST | `/api/analytics/query` | Natural-language analytics pipeline |
| POST | `/api/sql/validate` | Validate SQL without executing it |
| POST | `/api/sql/execute` | Optional direct validated SQL execution |
| GET | `/api/data/schema` | Discover database schema |
| GET | `/api/data/semantic` | Semantic context |
| GET | `/api/data/semantic/validate` | Validate semantic definitions |
| GET | `/api/data/integrity` | Relationship and key integrity checks |
| GET | `/api/data/queries` | Verified SQL examples |
| GET | `/api/data/queries/validate` | Execute and check verified examples |
| GET | `/api/llm/health` | Ollama availability |
| POST | `/api/llm/generate-sql` | Generate structured SQL response |
| GET | `/api/a2ui/demo` | Initial dashboard surface |
| GET | `/api/a2ui/demo/update` | Updated dashboard data |
| POST | `/api/a2ui/actions` | Native A2UI actions |

### Example analytics request

```powershell
$body = @{ question = 'How many unique customers do we have?' } | ConvertTo-Json
Invoke-RestMethod -Uri 'http://127.0.0.1:8000/api/analytics/query' `
  -Method Post -ContentType 'application/json' -Body $body -TimeoutSec 240
```

Illustrative abbreviated response based on the verified customer count:

```json
{
  "status": "success",
  "question": "How many unique customers do we have?",
  "model": "llama3.2:1b",
  "sql": "SELECT COUNT(DISTINCT customer_unique_id) AS total_customers FROM customers",
  "visualization": "number",
  "columns": ["total_customers"],
  "rows": [{"total_customers": 96096}],
  "row_count": 1,
  "truncated": false
}
```

The full response also includes explanation, assumptions, tables used, clarification, timings, warnings and error information. Domain-level failures use structured statuses; invalid request bodies return HTTP 422. Direct execution is disabled by default and returns HTTP 403 when disabled.

## Security and reliability

- Single read-only SELECT queries, including supported nonrecursive CTEs.
- Schema-aware table and column validation and a SQL function allowlist.
- Rejection of mutation statements, multiple statements and external file access.
- Read-only DuckDB connections with external access and automatic extension loading disabled.
- Execution defaults: 1,000 returned rows, 15-second best-effort query interruption, 512 MB DuckDB memory setting and two threads.
- Structured error handling and chart compatibility checks.

These controls are defense in depth, not a complete security sandbox. Authentication, authorization, rate limiting, hard resource isolation and concurrency testing are not complete. Keep the development server on localhost; do not expose it publicly or use it with sensitive production data. Resolve outstanding dependency audit findings before deployment.

## Testing

From the activated backend directory, with the ingested Olist database available:

```powershell
python -m sql_service.test_validator
python -m sql_service.test_executor
python -m sql_service.test_service
python -m api.test_analytics_routes
```

| Suite | Test cases |
|---|---:|
| SQL validation | 20 |
| SQL execution | 15 |
| Analytics orchestration | 10 |
| REST API integration | 16 |
| Total | 61 |

Backend test completion was reported during development. Rerun the suites against the current checkout to reproduce results. The orchestration and API suites mock LLM responses where appropriate; passing them does not prove natural-language SQL accuracy. Separately test live Ollama queries, frontend builds, chart rendering and numerical correctness against reference SQL.

## Performance and limitations

An earlier local smoke test returned 96,096 customers with approximately 86 seconds of SQL generation and 88 milliseconds of SQL execution. This is a single development observation, not a benchmark. Model inference and context construction dominate latency in that run.

The current small model may generate incorrect SQL or unsuitable visualization recommendations. SQL validation establishes structural and safety constraints, not business correctness. The dataset is historical, and the application does not provide live inventory, forecasting or profit analysis. The current chat history is held in frontend state and is not supplied as multi-turn model context.

## Comparison with Databricks Genie

| Area | AgentforAnalytics | Databricks Genie |
|---|---|---|
| Execution | Local DuckDB | Managed Databricks SQL |
| Model | Configurable local Ollama | Managed AI capabilities |
| Business context | Custom YAML and SQL examples | Genie configuration and governed metadata |
| UI | React, A2UI and Recharts | Integrated managed analytics interface |
| Governance | Development-level read-only controls | Enterprise governance integration |
| Deployment | Local development | Cloud platform |

This project is inspired by Genie, not affiliated with Databricks and not a claim of feature or performance parity.

## Roadmap

- [x] Data ingestion, schema discovery and semantic modeling
- [x] Local LLM integration and structured SQL generation
- [x] SQL validation, bounded execution and analytics APIs
- [x] Native A2UI overview dashboard and refresh actions
- [x] Backend automated test suites
- [ ] Verify integrated chat and Recharts visualization implementation on the current checkout
- [ ] Intelligent context retrieval and trusted query routing
- [ ] SQL self-correction and result interpretation
- [ ] Custom native A2UI chart catalog and backend-generated dashboards
- [ ] Conversational memory and multi-step analytical reasoning
- [ ] Feedback, accuracy benchmarking and performance optimization
- [ ] Multiple datasets, governance and unified startup/deployment

## Repository hygiene

Do not commit virtual environments, `node_modules`, build output, local `.env` files, raw datasets or generated DuckDB databases. Maintain dependency manifests and example environment files for reproducible setup. Review dataset and dependency licensing before distribution.

## License and acknowledgments

No project license has been specified yet. Add a `LICENSE` file after selecting appropriate terms; public source availability alone does not grant an open-source license.

Built with DuckDB, FastAPI, Ollama, React, A2UI, SQLGlot and Recharts. Demonstration data is provided by Olist. The conversational analytics concept is inspired by Databricks Genie.
