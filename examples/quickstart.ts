// Minimal zero-dependency TypeScript/Node 20+ example calling us-property-risk-dossier
// Informational pre-screening only — not a formal Phase I ESA, FEMA flood determination, appraisal, insurance quote, or legal advice.
// Usage: APIFY_TOKEN=apify_api_... npx tsx examples/quickstart.ts

const token = process.env.APIFY_TOKEN;
if (!token) throw new Error('Set APIFY_TOKEN in your environment');

const endpoint =
  'https://api.apify.com/v2/acts/enthralled_watermill_ang~us-property-risk-dossier/run-sync-get-dataset-items';

const res = await fetch(endpoint, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${token}`,
  },
  body: JSON.stringify({
    address: '1600 Ocean Dr, Miami Beach, FL 33139',
    detailLevel: 'verdict',
  }),
});

if (!res.ok) throw new Error(`HTTP ${res.status}: ${await res.text()}`);
const items = await res.json();
console.log(JSON.stringify(items, null, 2));

export {};
