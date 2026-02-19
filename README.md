# PCCA App (FastAPI + Postgres)

## Run (Docker)
1) Copy env:
   cp .env.example .env
   (edit .env)

2) Start:
   docker compose up --build

API:
- http://localhost:8000/health
- http://localhost:8000/students

## Example calls
Create student:
curl -s -X POST http://localhost:8000/students \
  -H 'Content-Type: application/json' \
  -d '{"first_name":"John","last_name":"Doe","grade":"3"}'

List:
curl -s http://localhost:8000/students
