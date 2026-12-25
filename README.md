# US Property Risk Dossier: Zillow / Redfin Flood, EPA & NRI Enricher

**One API call. Five official US government sources. Built to chain onto Zillow, Redfin & Realtor.com datasets or run via Apify MCP.**

Enrich any US street address—or chain directly from Zillow, Redfin, Realtor.com, Clay, or CSV datasets—with **FEMA Flood Zones (NFHL)**, **FEMA National Risk Index (NRI)** hazards, **EPA ECHO** regulated & Superfund facilities, and **US Census ACS 5-Year** tract demographics.

Built for real estate underwriting, insurance pre-screening, due diligence pipelines, and AI agents via **Apify MCP (`mcp.apify.com`)**.

---

## Why This Actor

Most property screening tools force you to stitch together 4–5 separate APIs or pay $30–$80 per 1,000 addresses for bloated payloads that overflow LLM context windows.

| Capability | Flood-Only Scrapers | Hazard-Only Scrapers | **US Property Risk Dossier** |
| :--- | :---: | :---: | :---: |
| **FEMA NFHL** (Flood Zone, SFHA, BFE, FIRM Panel) | Yes | Partial | **Yes** |
| **FEMA NRI** (Composite Risk, EAL, SVI, Top Perils) | No | Yes | **Yes** |
| **EPA ECHO** (Active Violations, RCRA, Superfund/SEMS) | No | No | **Yes** |
| **US Census ACS 5-Year** (Income, Home Value, Rent, Vacancy) | No | No | **Yes** |
| **Zillow / Redfin / Realtor Auto-Chaining + Underwriting Ratios** | Manual | No | **Native (`records`, `datasetUrl`, `sourceDatasetId`)** |
| **Agent-First Token Granularity (`verdict` ~400 B)** | No | No | **Yes (`verdict` / `summary` / `full` + `fields`)** |
| **Per-Record Primary-Source Citation URLs** | Rare | Rare | **Yes (every source URL included)** |
| **Zero-Charge Billing Guardrail (`$0` on Errors)** | Varies | No | **Guaranteed `$0` on invalid address or outage** |

---

## Transparent Pay-Per-Event Pricing

- **Price:** **`$0.008` per verified property dossier** (`$8.00` per 1,000 properties).
- **Apify Plan Discounts:** Eligible for Apify Bronze (Starter), Silver (Scale), and Gold (Business) automatic store discounts.
- **Zero-Charge Guarantee:** You are charged **$0.00** if an address fails geocoding, if any requested upstream government API returns `429`/`503`/timeout, or if the record fails strict schema validation.
- **Zero Idle Burn:** Standard on-demand execution (`usesStandbyMode: false`, 128–256 MB RAM, pure HTTP—no headless browser overhead).

---

## Agent-First Token Granularity (`detailLevel`)

Control exact payload size for your downstream consumer—from compact AI agent tool calls to full due-diligence archives:

| Mode | Typical Size | Best For |
| :--- | :---: | :--- |
| `"verdict"` | **~400 bytes** *(<= 500 B)* | Claude, Cursor, LangGraph, n8n AI Agents, high-volume triage (includes 1-line `signal`) |
| `"summary"` *(default)* | **~3.0 KB** | Underwriting tables, Clay/Sheets enrichment, Slack alerts, primary-source citations |
| `"full"` | **~20 KB** | Complete due-diligence dossiers (up to 50 nearest EPA facilities, full FIRM/ACS/geocode metadata) |

You can also pass `fields` to project an allowlisted subset of top-level keys (e.g., `["addr", "tier", "score", "flood", "sfha"]` in `verdict` mode, or `["matchedAddress", "riskTier", "floodZone", "sfha"]` in `summary` mode).

### 1. `"verdict"` Mode (402 bytes — Strictly `<= 500 B`)

Ideal for 1-shot AI agent / MCP calls (`{"address": "1600 Ocean Dr, Miami Beach, FL 33139", "detailLevel": "verdict"}`). Includes a deterministic 1-line `signal` and optional `priceRatio` when chained with a listing price:

```json
{
  "status": "verified",
  "billed": true,
  "addr": "1600 Ocean Dr, Miami Beach, Florida, 33139",
  "lat": 25.7876,
  "lng": -80.1297,
  "tier": "ELEVATED",
  "score": 58,
  "flood": "AE",
  "sfha": true,
  "nri": "Relatively Low",
  "epa": 122,
  "epaViol": 0,
  "medHome": 551900,
  "signal": "Zone AE (SFHA); CFLD/HRCN high; 122 EPA (0 viol)",
  "flags": [
    "SFHA_MANDATORY_FLOOD_INSURANCE",
    "NRI_CFLD_HIGH",
    "NRI_HRCN_HIGH",
    "HIGH_INDUSTRIAL_FACILITY_DENSITY"
  ]
}
```

### 2. `"summary"` Mode (~3.0 KB — Default)

Includes structured summaries for every requested module, optional underwriting ratios when chained with listing prices, and clickable primary-source citation URLs:

```json
{
  "status": "verified",
  "billed": true,
  "inputAddress": "1600 Ocean Dr, Miami Beach, FL 33139",
  "matchedAddress": "1600 Ocean Dr, Miami Beach, Florida, 33139",
  "coordinates": { "lat": 25.7876, "lng": -80.1297 },
  "tractFips": "12086004205",
  "riskScore": 58,
  "riskTier": "ELEVATED",
  "flags": [
    "SFHA_MANDATORY_FLOOD_INSURANCE",
    "NRI_CFLD_HIGH",
    "NRI_HRCN_HIGH",
    "HIGH_INDUSTRIAL_FACILITY_DENSITY",
    "HIGH_TRACT_VACANCY_44PCT"
  ],
  "floodZone": "AE",
  "sfha": true,
  "nriRating": "Relatively Low",
  "epaFacilities": 122,
  "medianHomeValue": 551900,
  "floodSummary": {
    "floodZone": "AE",
    "sfha": true,
    "riskLevel": "HIGH",
    "baseFloodElevationFt": 8,
    "firmPanelId": "12086C0317L",
    "floodway": false
  },
  "hazardsSummary": {
    "compositeRiskScore": 52,
    "compositeRiskRating": "Relatively Low",
    "socialVulnerabilityRating": "Very High",
    "topHazards": [
      { "code": "CFLD", "label": "Coastal Flooding", "score": 96.32, "rating": "Relatively High" },
      { "code": "HRCN", "label": "Hurricane", "score": 94.31, "rating": "Relatively High" },
      { "code": "WFIR", "label": "Wildfire", "score": 68.61, "rating": "Very Low" }
    ]
  },
  "environmentalSummary": {
    "searchRadiusMiles": 1,
    "facilityCount": 122,
    "facilitiesWithActiveViolations": 0,
    "superfundSiteCount": 0,
    "rcraFacilityCount": 78,
    "nearestFacilityMiles": 0.05
  },
  "demographicsSummary": {
    "acsDataset": "acs2024_5yr",
    "population": 1892,
    "medianHouseholdIncomeUsd": 70143,
    "medianHomeValueUsd": 551900,
    "medianGrossRentUsd": 1806,
    "vacancyRatePct": 43.5
  },
  "underwriting": {
    "listingPriceUsd": 1450000,
    "priceToTractMedianRatio": 2.63,
    "rentToPriceMonthlyPct": 0.125
  },
  "citations": {
    "geocoder": "https://geocoding.geo.census.gov/geocoder/geographies/coordinates?...",
    "flood": "https://hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer/28/query?...",
    "hazards": "https://services.arcgis.com/XG15cJAlne2vxtgt/arcgis/rest/services/National_Risk_Index_Census_Tracts/FeatureServer/0/query?...",
    "environmental": "https://echodata.epa.gov/echo/echo_rest_services.get_facility_info?...",
    "demographics": "https://api.censusreporter.org/1.0/data/show/latest?table_ids=B19013,B25077,B25064,B25002,B01003&geo_ids=14000US12086004205"
  },
  "sourceMetadata": {
    "sourceUrl": "https://www.zillow.com/homedetails/1600-Ocean-Dr-Miami-Beach-FL-33139/43898211_zpid/",
    "listingId": "43898211",
    "listingPriceUsd": 1450000
  },
  "generatedAt": "2026-12-24T01:07:36.175Z",
  "disclaimer": "Informational pre-screening dossier derived from official US government open data (US Census, FEMA NFHL, FEMA NRI, EPA ECHO). Not a formal Phase I ESA, LOMA/flood determination, insurance quote, or legal advice."
}
```

### 3. `"full"` Mode (~20 KB)

Returns everything in `"summary"` plus:
- Full `geocode` object (`stateFips`, `countyFips`, `tractCode`, `tractFips`, `tigerLineId`, `latencyMs`)
- Complete `flood` object (`zoneSubtype`, `firmEffectiveDate`, `floodway`, `latencyMs`)
- Complete `hazards` object (`expectedAnnualLossScore`, `communityResilienceScore`, and `allHazards` across Hurricane, Coastal Flooding, Riverine/Inland Flooding, Wildfire, Earthquake, Tornado, and Hail)
- Complete `environmental` object including up to **50 nearest EPA facilities** sorted by Haversine distance (`registryId`, `name`, `address`, `city`, `state`, `distanceMiles`, `activeViolation`, `quartersInNonCompliance`, `isSuperfund`, `isRcra`, `isCleanAir`, `isCleanWater`, `formalEnforcementActions`)
- Complete `demographics` object (`totalHousingUnits`, `vacantHousingUnits`, `medianGrossRentUsd`, `vacancyRatePct`)

---

## Zillow, Redfin & Realtor.com Chaining

Pass listings directly from popular Apify real estate scrapers without writing glue scripts. The Actor runs under **`LIMITED_PERMISSIONS`** (required for `mcp.apify.com` auto-discovery) and supports three chaining paths:

1. **`records[]` (Recommended for MCP, n8n, Make, Clay):** Pass an inline JSON array of listing objects.
2. **`datasetUrl` (HTTPS JSON or CSV):** Pass an exported dataset URL from any scraper, S3 bucket, or spreadsheet export.
3. **`sourceDatasetId`:** Pass an Apify Dataset ID accessible under your caller permissions.

### Zero-Code Apify Chaining (`maxcopell/zillow-detail-scraper` / `tri_angle/redfin-search`)

1. Open your Zillow, Redfin, or Realtor.com scraper in Apify Console and go to **Integrations -> Add Webhook / Connect Actor**.
2. Target `enthralled_watermill_ang/us-property-risk-dossier` on `ACTOR.RUN.SUCCEEDED` with payload:
   ```json
   {
     "datasetUrl": "https://api.apify.com/v2/datasets/{{resource.defaultDatasetId}}/items?format=json&clean=true",
     "detailLevel": "summary",
     "includeSourceRecord": true
   }
   ```
3. Every finished Zillow/Redfin scrape automatically produces a flood, EPA, NRI, and Census-enriched underwriting dataset with `priceToTractMedianRatio` and `rentToPriceMonthlyPct` attached.

### Auto-Detected Fields & Underwriting Ratios

| Source | Auto-Detected Address Fields | Auto-Detected Passthrough Keys |
| :--- | :--- | :--- |
| **Zillow** (`maxcopell/zillow-*`, `one-api/zillow-*`) | `address`, `address.streetAddress/city/state/zipcode`, `addressStreet/City/State/Zipcode` | `zpid`, `detailUrl`/`url`, `unformattedPrice`/`price` |
| **Redfin** | `address`, `streetLine.value`, `city`, `state`, `zip`/`postalCode` | `url`, `price.value`/`price` |
| **Realtor.com** (`epctex/realtor-*`, `memo23/realtor-*`) | `address.line`, `location.address.line`, `city`/`locality`, `state_code`/`region`, `postal_code` | `property_id`/`listing_id`, `permalink`/`href` |
| **Generic CSV / Clay / Sheets** | `full_address`, `fullAddress`, `property_address`, `street_address`, `street` + `city`/`state`/`zip` | Row index (`sourceRowIndex`) |

### Batch Performance & Underwriting Ratios

- **Coordinate Fast-Path:** When chained Zillow, Redfin, Realtor.com, or CSV records already include valid US `lat`/`lng` coordinates (`latLong`, `hdpData.homeInfo`, `coordinate`, `lat`/`lng`/`lon`), the Actor skips street geocoding and queries Census `geographies/coordinates` in 1 hop (~150 ms), falling back to full geocoding only if needed.
- **In-Run Singleflight `GEOID` Cache:** On multi-property ZIP or neighborhood batches, tract-level FEMA NRI and Census ACS requests are automatically deduplicated in-memory by 11-digit `tractFips` (parcel-level FEMA NFHL flood and coordinate-radius EPA queries always run fresh per property).
- **Automatic Underwriting Ratios:** When a chained record includes a listing price (`unformattedPrice`, `price`, etc.) and `demographics` is enabled, `summary` and `full` outputs compute `underwriting.priceToTractMedianRatio` and `underwriting.rentToPriceMonthlyPct` (and `verdict` includes `priceRatio`).

---

## Primary Data Sources & Provenance

Every verified record includes exact clickable query URLs in `citations` for independent auditability:

| Module | Official Primary Source | Endpoint / Dataset |
| :--- | :--- | :--- |
| **Geocoding & Tract** | US Census Bureau Geocoder *(ArcGIS World Geocoder USA fallback -> Census `geographies/coordinates`)* | `geocoding.geo.census.gov` (`Public_AR_Current` / `Current_Current`) |
| **Flood (`flood`)** | FEMA National Flood Hazard Layer (NFHL) | `hazards.fema.gov` ArcGIS REST `NFHL/MapServer/28` (Flood Zones) & `MapServer/3` (FIRM Panels, matched by `DFIRM_ID`) |
| **Hazards (`hazards`)** | FEMA National Risk Index (NRI) | FEMA ArcGIS `National_Risk_Index_Census_Tracts` FeatureServer (Census Tract GEOID) |
| **Environmental (`environmental`)** | US EPA ECHO (Enforcement and Compliance History Online) | `echodata.epa.gov` `get_facility_info` (street/city/state, RCRA, Superfund/SEMS, Clean Air/AIR, Clean Water/NPDES, active violations, formal enforcement actions) |
| **Demographics (`demographics`)** | US Census American Community Survey (ACS) 5-Year (`acs2024_5yr`) | Zero-key Census Reporter API (`api.censusreporter.org`) backed by official Census ACS tables `B19013`, `B25077`, `B25064`, `B25002`, `B01003` (supports optional `CENSUS_API_KEY` for direct `api.census.gov` access) |

---

## Quick Start: Apify MCP Server (`mcp.apify.com`)

Pin this Actor directly in Claude Desktop, Cursor, n8n AI Agent, or LangGraph using `{"address": "...", "detailLevel": "verdict"}` for ~400-byte tool responses:

```text
https://mcp.apify.com/?actors=enthralled_watermill_ang~us-property-risk-dossier
```

See [distribution/mcp-configs.md](./distribution/mcp-configs.md) for copy-paste JSON/Python configs, [distribution/n8n-real-estate-screener.json](./distribution/n8n-real-estate-screener.json) for an importable n8n workflow, and [distribution/clay-make-guide.md](./distribution/clay-make-guide.md) for Clay & Make.com column mapping.

---

## One-Click Live Demo Tasks (Apify Console)

Try pre-configured runs directly before wiring MCP, n8n, or Clay:

| Demo Task | Best For | Open in Apify Console |
| :--- | :--- | :--- |
| **1-Shot MCP Agent Verdict Mode** | Testing `<= 500 B` agent verdicts | [Run Task](https://console.apify.com/actors/tasks/DIxa8mvmbJkNEXLPx) |
| **Zillow / Redfin Chaining + Underwriting** | Listing prices + `priceToTractMedianRatio` | [Run Task](https://console.apify.com/actors/tasks/zC6ror8qA8O3bEzuV) |
| **Miami & Coastal SFHA Flood Batch** | Coastal Zone AE/VE, BFE & FIRM panels | [Run Task](https://console.apify.com/actors/tasks/aF1gBzXHV3OgoPYeC) |
| **CRE Environmental Pre-Screen (2 mi)** | Full EPA ECHO, RCRA & Superfund list | [Run Task](https://console.apify.com/actors/tasks/CR97kC9xgFNIQ7CGN) |
| **Minimal Field-Projected Triage** | 6-key ultra-lean Clay/webhook payloads | [Run Task](https://console.apify.com/actors/tasks/Ha7BlBhYalOn6wZtk) |
| **Nationwide Portfolio Audit** | 5-city full 4-module batch + `portfolioRollup` | [Run Task](https://console.apify.com/actors/tasks/0B3vDbySPSttC0sxi) |

---

## Input Reference

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `mode` | `string` | `"unlock"` | `"unlock"` runs live 5-source ground truth (`$0.008`/verified dossier); `"preview"` (`$0`) returns coverage metadata and a static schema sample for `1600 Ocean Dr, Miami Beach, FL 33139`. |
| `address` | `string` | — | Single US street address for 1-shot MCP/agent calls (merged ahead of `addresses`). |
| `addresses` | `string[]` | — | US street addresses to enrich (up to 1,000). |
| `records` | `object[]` | — | Inline Zillow/Redfin/Realtor/CSV JSON objects. |
| `datasetUrl` | `string` | — | HTTPS URL returning a JSON array or CSV export. |
| `sourceDatasetId` | `string` | — | Optional Apify Dataset ID accessible under caller permissions. |
| `addressField` | `string` | *(auto)* | Optional dot-path (e.g., `address.streetAddress`) overriding auto-detection. |
| `maxItems` | `integer` | `50` | Hard safety cap on properties processed (`1–1000`). |
| `detailLevel` | `string` | `"summary"` | `"verdict"` (~400 B, <= 500 B), `"summary"` (~3 KB), or `"full"` (~20 KB). |
| `modules` | `string[]` | All 4 | Any subset of `["flood", "hazards", "environmental", "demographics"]`. |
| `fields` | `string[]` | *(all)* | Optional allowlist of top-level keys to return. |
| `epaRadiusMiles` | `number` | `1` | EPA ECHO search radius in miles (`0.1–5`). |
| `maxConcurrency` | `integer` | `3` | Concurrent addresses queried against government APIs (`1–10`). |
| `requestTimeoutMs` | `integer` | `12000` | Per-request HTTP timeout in milliseconds (`2000–30000`). |
| `includeSourceRecord` | `boolean` | `true` | Preserve safe `sourceMetadata` (`listingId`, `sourceUrl`, `listingPriceUsd`, `sourceRowIndex`). |

---

## Compliance & Informational Disclaimer

> **Informational Pre-Screening Only:** This Actor aggregates publicly available data from US federal agencies (US Census Bureau, FEMA NFHL, FEMA NRI, and US EPA ECHO) for rapid due-diligence pre-screening and portfolio triage.
>
> Output from this Actor is **not** a formal ASTM E1527 Phase I Environmental Site Assessment (ESA), an official FEMA Standard Flood Hazard Determination Form (SFHDF) or Letter of Map Amendment (LOMA), a licensed property appraisal, an insurance underwriting quote, or legal advice. Always verify material acquisition, lending, or insurance decisions with a licensed surveyor, environmental professional, flood determination vendor, or attorney.
