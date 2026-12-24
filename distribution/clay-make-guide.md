# Clay & Make.com Enrichment Guide

Use `us-property-risk-dossier` to enrich property spreadsheets, Zillow/Redfin scrapes, and CRM leads with zero glue code.

---

## 1. Clay HTTP API Enrichment Recipe

### Step 1: Add an HTTP API Column in Clay
- **Method:** `POST`
- **Endpoint:**
  ```text
  https://api.apify.com/v2/acts/enthralled_watermill_ang~us-property-risk-dossier/run-sync-get-dataset-items?token={{APIFY_TOKEN}}
  ```
- **Headers:**
  - `Content-Type`: `application/json`
- **Body (Single Row Enrichment):**
  ```json
  {
    "records": [
      {
        "address": "{{Property Address}}",
        "price": "{{Listing Price}}",
        "url": "{{Listing URL}}"
      }
    ],
    "detailLevel": "summary",
    "modules": ["flood", "hazards", "environmental", "demographics"],
    "includeSourceRecord": true
  }
  ```

> **Tip:** Set `"detailLevel": "verdict"` if you only need compact triage signals (~400 bytes, strictly `<= 500 B`) to feed into a downstream Claygent or OpenAI column.

### Step 2: Map Output Columns in Clay
Since `run-sync-get-dataset-items` returns a JSON array with 1 item per input row, map fields from index `[0]`:

| Clay Column Name | JSON Path (`summary` mode) | JSON Path (`verdict` mode) |
| :--- | :--- | :--- |
| **Verification Status** | `[0].status` | `[0].status` |
| **Risk Tier** | `[0].riskTier` | `[0].tier` |
| **Risk Score (0–100)** | `[0].riskScore` | `[0].score` |
| **FEMA Flood Zone** | `[0].floodZone` | `[0].flood` |
| **SFHA Mandatory Flood Ins.** | `[0].sfha` | `[0].sfha` |
| **Base Flood Elevation (ft)** | `[0].floodSummary.baseFloodElevationFt` | *(use summary)* |
| **FIRM Panel ID** | `[0].floodSummary.firmPanelId` | *(use summary)* |
| **FEMA NRI Rating** | `[0].nriRating` | `[0].nri` |
| **Top NRI Hazard** | `[0].hazardsSummary.topHazards[0].label` | *(use summary)* |
| **EPA Facilities (1 mi)** | `[0].epaFacilities` | `[0].epa` |
| **EPA Active Violations** | `[0].environmentalSummary.facilitiesWithActiveViolations` | `[0].epaViol` |
| **Superfund Sites (1 mi)** | `[0].environmentalSummary.superfundSiteCount` | *(use summary)* |
| **Tract Median Home Value** | `[0].medianHomeValue` | `[0].medHome` |
| **Tract Median HH Income** | `[0].demographicsSummary.medianHouseholdIncomeUsd` | *(use summary)* |
| **Price / Tract Median** | `[0].underwriting.priceToTractMedianRatio` | `[0].priceRatio` |
| **1-Line Risk Signal** | *(use verdict)* | `[0].signal` |
| **Risk Flags** | `[0].flags` | `[0].flags` |
| **FEMA Citation URL** | `[0].citations.flood` | *(use summary)* |

---

## 2. Make.com Scenario Recipe

### Architecture
`Google Sheets (Watch Rows)` → `Apify (Run an Actor)` → `Apify (Get Dataset Items)` → `Router` →
- **Route A (High Risk):** Filter `sfha = true` OR `riskScore >= 55` → `Slack (Create a Message)`
- **Route B (All Verified):** Filter `status = verified` → `Google Sheets (Update a Row)`

### Step-by-Step Module Setup
1. **Apify → Run an Actor (Synchronous):**
   - **Actor:** `enthralled_watermill_ang/us-property-risk-dossier`
   - **Run Synchronously:** `Yes`
   - **Input JSON:**
     ```json
     {
       "records": [
         {
           "address": "{{1.Address}}",
           "price": "{{1.ListPrice}}",
           "listingId": "{{1.PropertyID}}"
         }
       ],
       "detailLevel": "summary",
       "modules": ["flood", "hazards", "environmental", "demographics"]
     }
     ```
2. **Apify → Get Dataset Items:**
   - **Dataset ID:** `{{2.defaultDatasetId}}`
   - **Limit:** `1`
3. **Google Sheets → Update a Row:**
   - Map `riskTier`, `riskScore`, `floodZone`, `sfha`, `nriRating`, `epaFacilities`, `medianHomeValue`, and `citations.flood` directly from the dataset item output.
4. **Zero-Charge Safety Check:**
   - If `status` is `invalid_address`, `partial_outage`, or `upstream_error`, `billed` is guaranteed `false` (`$0.00`). Route failed rows to an "Address Review" tab using `errorCode` and `errorMessage`.
