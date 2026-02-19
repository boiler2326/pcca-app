You are working inside the repository at /opt/pcca-app as user pccaapp (no sudo).
Goal: finalize packaging/import stability + implement tuition feature end-to-end with consistent API-key auth and repo scripts.

Hard requirements:
1) Auth:
   - /health is public.
   - /students requires X-API-Key.
   - all /tuition endpoints require X-API-Key.
   - curl -i http://127.0.0.1:8001/students returns 401 without header.
   - with header X-API-Key: $PCCA_API_KEY returns 200.
2) Packaging/import stability:
   - Avoid circular imports between models modules.
   - app/schemas must be a proper package (directory) and support historical usage:
       from app import schemas
       schemas.StudentOut / schemas.StudentCreate must exist.
   - Ensure tuition schemas are importable too.
3) Migrations safety:
   - Alembic must discover all models consistently.
   - It must work with DATABASE_URL loaded from /opt/pcca-app/.env.
   - Do NOT directly edit /etc/systemd/system/*. If systemd unit changes are needed, write a patch/instructions file under /opt/pcca-app/ops/ (e.g., ops/systemd_pcca-app.patch + README).
4) Tuition feature:
   - Implement endpoints:
       POST /tuition/students/{student_id}/plan
       POST /tuition/students/{student_id}/invoices/generate
       GET  /tuition/students/{student_id}/invoices
       POST /tuition/invoices/{invoice_id}/payments
   - Validate student existence where applicable.
   - Update invoice status when payments cover amount due.
   - Keep simple, MVP fields and consistent schema naming.
5) Repo scripts:
   - scripts/pycompile.sh compiles all app/**/*.py
   - scripts/smoke.sh runs:
       - /health public check
       - /students 401 without key
       - /students 200 with key
       - /tuition endpoints 401 without key and reachable with key (status 200/404 acceptable if empty DB, but not 500)
6) Process:
   - Make small commits (at least 2):
       Commit A: packaging/import/migrations stabilization
       Commit B: tuition feature + scripts
   - After EACH commit, run:
       - /opt/pcca-app/venv/bin/python -m py_compile on all app/*.py (or scripts/pycompile.sh)
       - source /opt/pcca-app/.env && /opt/pcca-app/venv/bin/alembic upgrade head
   - At end, output:
       - summary of changes
       - exact commands to restart service and run smoke tests

Notes:
- Do not commit pcca.sqlite3 (if present) unless explicitly required; prefer ignoring it.
- Prefer clear module boundaries: models in app/models*.py, base in a neutral module, and schemas in app/schemas/.
- Keep changes minimal but correct; prioritize correctness over cleverness.
