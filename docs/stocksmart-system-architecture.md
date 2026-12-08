# StockSmart System Architecture Diagram

This diagram reflects the checked-in frontend pages, the shared browser API
helper, implemented FastAPI routes, SQLite database initialization, and
forecast/anomaly helpers.

```mermaid
flowchart LR
    subgraph Browser["Browser: static HTML, CSS, and JavaScript"]
        direction TB

        subgraph Pages["Frontend pages"]
            direction LR
            LOGIN["login.html<br/>sign in"]
            ADMIN["admin.html<br/>admin dashboard"]
            MANAGER["manager.html<br/>manager dashboard"]
            WAREHOUSE["warehouse.html<br/>warehouse operations"]
            CASHIER["cashier.html<br/>POS checkout"]
            STORE["store.html<br/>online store"]
        end

        APIJS["frontend/api.js<br/>JSON fetch helper<br/>reads token from localStorage;<br/>attaches Bearer authorization"]
        CSS["frontend/style.css"]

        LOGIN -->|"POST /api/login; stores returned token and role"| APIJS
        ADMIN -->|"GET /api/security/alerts, /api/quotes, /api/products<br/>POST /api/quotes/{quote_id}/approve"| APIJS
        MANAGER -->|"GET /api/quotes, /api/products<br/>POST /api/quotes/{quote_id}/approve"| APIJS
        WAREHOUSE -->|"POST /api/stock/adjust<br/>GET /api/orders/pick-route/{order_id}"| APIJS
        CASHIER -->|"GET /api/products<br/>POST /api/pos/checkout"| APIJS
        STORE -->|"GET /api/products<br/>POST /api/orders"| APIJS

        LOGIN -. loads .-> CSS
        ADMIN -. loads .-> CSS
        MANAGER -. loads .-> CSS
        WAREHOUSE -. loads .-> CSS
        CASHIER -. loads .-> CSS
        STORE -. loads .-> CSS
    end

    subgraph Backend["Python backend"]
        APP["backend/main.py<br/>FastAPI; Pydantic request models<br/>JWT authentication and role checks"]
        UNUSED["Other implemented routes not called by current page scripts:<br/>GET /api/health, /api/forecast, /api/admin/users, /api/suppliers<br/>POST /api/admin/users/{user_id}/toggle-lock, /api/products<br/>PATCH /api/orders/{order_id}/status"]
        AI["ai_engine/anomaly.py<br/>stock-reduction anomaly helper"]
        FORECAST["ai_engine/forecast.py<br/>Scikit-learn LinearRegression<br/>7-day per-SKU demand forecast"]
    end

    DB[("stocksmart.db<br/>SQLite")]
    SCHEMA["database/schema.sql<br/>table definitions and seed products"]
    SALES["ai_engine/sample_sales.csv<br/>forecast input"]

    APIJS -->|"HTTP fetch; JSON; API_BASE http://127.0.0.1:8001"| APP
    APP -->|"SQLite reads and writes;<br/>startup seeds users, suppliers, and quotes"| DB
    APP -.->|"loads on import"| SCHEMA
    SCHEMA -->|"SQL statements executed through backend"| DB
    APP -->|"calls for stock-reduction checks"| AI
    APP -->|"GET /api/forecast calls internally"| FORECAST
    SALES -->|"read by forecast helper"| FORECAST
```

## Implementation notes

- `backend/main.py` uses Python's `sqlite3` module to open `stocksmart.db`.
  Importing the backend executes `database/schema.sql` and initializes seed
  users, suppliers, and purchase quotes.
- The frontend is a set of static HTML pages with shared CSS and JavaScript;
  `api.js` sends JSON requests and attaches a Bearer token read from browser
  `localStorage`. Backend role checks protect the applicable routes.
- The AI helpers are Python modules called inside the backend, not separate
  HTTP services. Forecast input comes from `ai_engine/sample_sales.csv`.
- The frontend API helper targets port `8001`. The README's default Uvicorn
  command serves on port `8000`; the two ports must be aligned when running
  locally.
