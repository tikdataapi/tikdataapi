# Examples

An agent that speaks MCP needs none of these: connect `https://api.tikdataapi.com/mcp` directly.
Everything else has either an installable package or an example here.

## Installable packages

| Framework | Install | Source |
|---|---|---|
| LangChain, LangGraph | `pip install langchain-tikdataapi` | [../packages/langchain](../packages/langchain) |
| LlamaIndex | `pip install llama-index-tools-tikdataapi` | [../packages/llama-index](../packages/llama-index) |
| n8n | community node `n8n-nodes-tikdataapi` | [../packages/n8n](../packages/n8n) |
| Claude Code | `claude plugin install tikdataapi@tikdataapi` | [../plugins/tikdataapi](../plugins/tikdataapi) |

## Copy and paste

| File | Framework | Goes through |
|---|---|---|
| `crewai_tool.py` | CrewAI | the REST API |
| `vercel-ai-sdk.ts` | Vercel AI SDK | the `tikdataapi` npm package |
| `vercel-ai-sdk-mcp.ts` | Vercel AI SDK | the hosted MCP server |
| `openai_agents_sdk.py` | OpenAI Agents SDK | the hosted MCP server |

Set `TIKDATAAPI_KEY` from https://tikdataapi.com/dashboard. New keys start with 1,000 free credits, no card.

## Two rules worth putting in your system prompt

1. **Batch, never loop.** `get_users` takes many usernames and `get_videos` many video ids, each in one request.
2. **Ask for what you need.** `count` decides the bill; empty results and failures are free.
