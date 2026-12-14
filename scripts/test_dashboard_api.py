import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

# 1. Test root serving React index.html
res_root = client.get("/")
assert res_root.status_code == 200, f"Root status {res_root.status_code}"
assert "<!doctype html>" in res_root.text.lower()
print("[PASS] React frontend served at /: 200 OK")

# 2. Test dashboard overview endpoint
res_dash = client.get("/api/v1/dashboard/overview")
assert res_dash.status_code == 200, f"Dashboard status {res_dash.status_code}"
data = res_dash.json()
assert "stats" in data
assert "graph" in data
assert "shap_importance" in data
assert "timeline_data" in data
print("[PASS] Dashboard API /api/v1/dashboard/overview: 200 OK")
print(f"       Case ID: {data['stats']['case_id']}")
print(f"       Graph Nodes: {len(data['graph']['nodes'])}, Links: {len(data['graph']['links'])}")
print(f"       Audit Chain Verified: {data['stats']['chain_verified']}")

# 3. Test court report html endpoint
res_report = client.get("/api/v1/dashboard/report-html")
assert res_report.status_code == 200, f"Report status {res_report.status_code}"
assert "UniForensic" in res_report.text
print("[PASS] Court Report HTML endpoint /api/v1/dashboard/report-html: 200 OK")
