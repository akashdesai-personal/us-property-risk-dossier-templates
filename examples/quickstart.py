"""Minimal zero-dependency Python example calling us-property-risk-dossier.

Informational pre-screening only — not a formal Phase I ESA, FEMA flood
determination, property appraisal, insurance quote, or legal advice.

Usage:
    APIFY_TOKEN=apify_api_... python3 examples/quickstart.py
"""
import json
import os
import urllib.request

token = os.environ.get("APIFY_TOKEN")
if not token:
    raise SystemExit("Set APIFY_TOKEN in your environment")

url = (
    "https://api.apify.com/v2/acts/"
    "enthralled_watermill_ang~us-property-risk-dossier/run-sync-get-dataset-items"
)
payload = json.dumps(
    {
        "address": "1600 Ocean Dr, Miami Beach, FL 33139",
        "detailLevel": "verdict",
    }
).encode("utf-8")

req = urllib.request.Request(
    url,
    data=payload,
    method="POST",
    headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
    },
)
with urllib.request.urlopen(req, timeout=60) as resp:
    print(json.dumps(json.loads(resp.read().decode("utf-8")), indent=2))
