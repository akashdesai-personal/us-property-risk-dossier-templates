# Apify MCP Server Configurations (`mcp.apify.com`)

`us-property-risk-dossier` runs under **`LIMITED_PERMISSIONS`** so it is auto-discoverable on `mcp.apify.com`. Pin the Actor via query parameter to avoid searching across 130,000+ tools and keep agent latency low.

Replace `enthralled_watermill_ang` with the published Apify Store username and `<YOUR_APIFY_TOKEN>` with your Apify API token.

> **Token Budget Best Practice:** Instruct your agent to pass `"address": "..."` with `"detailLevel": "verdict"` (~400 bytes, strictly `<= 500 B`, including a 1-line `signal`) for 1-shot lookups and multi-property triage, and escalate to `"detailLevel": "summary"` (~3 KB) or `"full"` (~20 KB) only for finalists.

### 1-Shot MCP Tool Input & Response (~402 bytes)

**Input:**
```json
{
  "address": "1600 Ocean Dr, Miami Beach, FL 33139",
  "detailLevel": "verdict"
}
```

**Response:**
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

---

## 1. Claude Desktop (`claude_desktop_config.json`)

Add to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows):

```json
{
  "mcpServers": {
    "property-risk-dossier": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "https://mcp.apify.com/?actors=enthralled_watermill_ang~us-property-risk-dossier",
        "--header",
        "Authorization: Bearer ${APIFY_TOKEN}"
      ],
      "env": {
        "APIFY_TOKEN": "<YOUR_APIFY_TOKEN>"
      }
    }
  }
}
```

---

## 2. Cursor (`.cursor/mcp.json`)

Create `.cursor/mcp.json` in your workspace (or `~/.cursor/mcp.json` globally):

```json
{
  "mcpServers": {
    "property-risk-dossier": {
      "url": "https://mcp.apify.com/?actors=enthralled_watermill_ang~us-property-risk-dossier",
      "headers": {
        "Authorization": "Bearer <YOUR_APIFY_TOKEN>"
      }
    }
  }
}
```

---

## 3. n8n AI Agent (`MCP Client Tool` Node)

1. Add an **AI Agent** node and attach the **MCP Client Tool** sub-node.
2. Configure **MCP Client Tool**:
   - **SSE / Streamable HTTP Endpoint:**
     `https://mcp.apify.com/?actors=enthralled_watermill_ang~us-property-risk-dossier`
   - **Authentication:** `Header Auth`
     - **Name:** `Authorization`
     - **Value:** `Bearer <YOUR_APIFY_TOKEN>`
   - **Tools to Include:** `All` (only the pinned `us-property-risk-dossier` tool will be exposed).
3. Add to your AI Agent system prompt:
   > When screening US properties, call `us-property-risk-dossier` with `detailLevel: "verdict"` for initial triage and `detailLevel: "summary"` when the user asks for FEMA FIRM panels, EPA breakdowns, or primary-source citations. Always note that results are informational pre-screening, not a Phase I ESA or formal flood determination.

---

## 4. LangGraph (Python `langchain-mcp-adapters`)

```python
import asyncio
import os
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent


async def main():
    apify_token = os.environ["APIFY_TOKEN"]
    actor_slug = os.environ.get(
        "PROPERTY_RISK_ACTOR", "enthralled_watermill_ang~us-property-risk-dossier"
    )

    client = MultiServerMCPClient(
        {
            "property_risk": {
                "transport": "streamable_http",
                "url": f"https://mcp.apify.com/?actors={actor_slug}",
                "headers": {"Authorization": f"Bearer {apify_token}"},
            }
        }
    )

    tools = await client.get_tools()
    agent = create_react_agent("openai:gpt-4o-mini", tools)

    result = await agent.ainvoke(
        {
            "messages": [
                (
                    "user",
                    "Screen 1600 Ocean Dr, Miami Beach, FL 33139 and 1437 Bannock St, Denver, CO 80202 "
                    "using detailLevel='verdict' and compare flood and EPA risk.",
                )
            ]
        }
    )
    print(result["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
```
