# Unified Customer Activity Service

A backend service that integrates data from multiple external systems (CRM, Support)
and exposes a unified API for accessing customer activities.

## Tech Stack

- **FastAPI** — web framework
- **SQLAlchemy** — ORM for database interactions
- **SQLite** — local database storage
- **httpx** — async HTTP client for external API calls
- **Docker** — containerization

---

## Project Structure
```
unified-activity-service/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app and routes
│   ├── models.py            # SQLAlchemy database models
│   ├── schemas.py           # Pydantic schemas for request/response
│   ├── database.py          # Database connection and session setup
│   ├── services/
│   │   ├── __init__.py
│   │   ├── crm_client.py    # Fetches customers from CRM system
│   │   ├── support_client.py # Fetches tickets from support system
│   │   └── sync.py          # Orchestrates sync logic
├── tests/
│   ├── __init__.py
│   └── test_api.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## Setup Instructions

### Option 1 — Run Locally

**1. Clone the repository**
```bash
git clone <your-repo-url>
cd unified-activity-service
```

**2. Create and activate a virtual environment**
```bash
python -m venv venv

# Mac/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Start the server**
```bash
uvicorn app.main:app --reload
```

Server runs at: `http://localhost:8000`

---

### Option 2 — Run with Docker
```bash
docker compose up --build
```

Server runs at: `http://localhost:8000`

No other setup required.

---

## API Documentation

Once the server is running, visit:
```
http://localhost:8000/docs
```
FastAPI automatically generates an interactive Swagger UI with all endpoints.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/sync` | Fetch and store data from all external systems |
| GET | `/customers` | List all customers |
| GET | `/customers/{id}/activities` | Get all activities for a specific customer |
| GET | `/activities` | List all activities with optional filters |

### Filtering Activities

| Filter | Example |
|--------|---------|
| By source | `/activities?source=support` |
| By type | `/activities?type=ticket` |
| Combined | `/activities?source=support&type=ticket` |

---

## Example Requests

### Sync data from external systems
```bash
curl -X POST http://localhost:8000/sync
```

Expected response:
```json
{
  "status": "sync complete",
  "results": {
    "customers": 10,
    "activities": 100,
    "errors": []
  }
}
```

### Get all customers
```bash
curl http://localhost:8000/customers
```

Expected response:
```json
[
  {
    "id": 1,
    "name": "Leanne Graham",
    "email": "Sincere@april.biz"
  }
]
```

### Get activities for a specific customer
```bash
curl http://localhost:8000/customers/1/activities
```

### Filter activities by source
```bash
curl "http://localhost:8000/activities?source=support"
```

### Filter activities by type
```bash
curl "http://localhost:8000/activities?type=ticket"
```

---

## External Systems Integrated

| System | URL | Data |
|--------|-----|------|
| CRM | `https://jsonplaceholder.typicode.com/users` | Customers |
| Support | `https://jsonplaceholder.typicode.com/posts` | Tickets |

---

## Error Handling

The service handles the following failure scenarios gracefully:

- **External API failure** — if a fetch fails, the error is logged and the sync continues with the remaining systems. The endpoint still returns a success response with error details in the results.
- **Missing or malformed fields** — records with missing required fields (like id) are skipped silently.
- **Orphaned activities** — activities referencing a customer_id not present locally are still stored, avoiding data loss.
- **Duplicate records** — running `/sync` multiple times will not create duplicates. The service uses an upsert pattern — existing records are updated, new ones are inserted.

---

## Design Questions

### 1. Scaling the System

For millions of daily activities, I would move away from synchronous
processing and introduce a message queue (e.g. Redis + Celery).
The /sync endpoint would publish a job to the queue instead of doing the
work directly, and worker processes would handle fetching and storing in
the background.

For the database, I would migrate from SQLite to PostgreSQL and add
indexes on frequently queried columns like customer_id, source, and type.
For read-heavy endpoints like /activities, a caching layer (Redis) would
reduce repeated DB hits significantly.

If ingestion volume becomes very high, the sync workers could be scaled
horizontally — multiple workers processing different chunks of data in
parallel.

---

### 2. Adding New Integrations

The system is designed so that adding a new integration only requires
two things: a new client file and a small addition to the sync orchestrator.

Each external system has its own client module (e.g. crm_client.py,
support_client.py) responsible only for fetching and returning raw data.
The sync service then normalizes that raw data into the shared internal
schema (Customer, Activity).

To add ERPNext for example, I would create erp_client.py with a
fetch function, then map its fields to the Activity model in sync.py.
No other part of the system needs to change. This follows the
Open/Closed Principle — open for extension, closed for modification.

---

### 3. Data Consistency

Currently the sync uses an upsert pattern — if a record already exists
it gets updated, if not it gets inserted. This handles basic updates from
external systems on each sync run.

For deletions, the external system would return fewer records than
previously synced. To handle this properly, I would track a last_synced_at 
timestamp and compare the set of returned IDs against what is stored
locally. Records no longer present in the external system could either be
soft-deleted (marking them inactive) or flagged for review rather than
hard-deleted, to preserve historical data.

For more advanced consistency, a webhook-based approach would be ideal —
external systems push change events to our service in real time rather
than waiting for the next sync cycle.

---

## Assumptions

- External system IDs are treated as stable — the same ID always refers
  to the same record.
- All activities from the support system are classified as type `ticket`.
- SQLite is used for simplicity. In production this would be replaced
  with PostgreSQL.
- No authentication is implemented as it was not part of the requirements.