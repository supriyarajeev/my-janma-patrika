"""Capture calculation and interpretation outputs for invented births, to compare before and after a content-only change."""
import sys, json, io, hashlib, re
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from jyotisha.api import app
from jyotisha import __version__, taxonomy
import pypdf
out = sys.argv[1]
c = TestClient(app)
BIRTHS = [("1990-01-15", "06:30:00", 12.9716, 77.5946, "Bengaluru"), ("1975-06-15", "12:00:00", 13.0827, 80.2707, "Chennai"),
          ("1985-03-02", "09:15:00", 40.7128, -74.0060, "New York"), ("1996-02-29", "23:58:00", 51.5074, -0.1278, "London"),
          ("2012-06-15", "12:00:00", 13.0827, 80.2707, "Chennai")]
res = {}
def clean(t): return t.replace(__version__, "VERSION")
for d, t, la, lo, name in BIRTHS:
    body = {"birth_date": d, "birth_time": t, "latitude": la, "longitude": lo, "place_name": name}
    k = f"{name} {d}"
    r = c.post("/v1/chart", json=body); assert r.status_code == 200, r.text[:200]
    res[k + " chart"] = clean(json.dumps(r.json(), sort_keys=True))
    r = c.post("/v1/areas", json=body); assert r.status_code == 200
    res[k + " areas"] = clean(json.dumps(r.json(), sort_keys=True))
    areas = r.json()
    keys = [a.get("key") or a.get("id") for a in (areas.get("areas") or areas if isinstance(areas, dict) else areas)]
    for a in keys:
        r = c.post("/v1/area", json=dict(body, area=a)); assert r.status_code == 200, (a, r.text[:200])
        res[f"{k} area {a}"] = clean(json.dumps(r.json(), sort_keys=True))
    for kind in ("kundali", "essential", "comprehensive"):
        r = c.post("/v1/report.pdf?kind=" + kind, json=body)
        assert r.status_code == 200, (kind, r.text[:300])
        pdf = pypdf.PdfReader(io.BytesIO(r.content))
        res[f"{k} pdf {kind}"] = clean(f"pages={len(pdf.pages)}\n" + "\n".join(p.extract_text() for p in pdf.pages))
json.dump(res, open(out, "w"))
print(len(res), "outputs", hashlib.sha256(json.dumps(res, sort_keys=True).encode()).hexdigest()[:16])
