# tikdataapi

Read-only public TikTok data for developers, researchers and AI agents. Profiles, videos, the videos of an
account, comments, replies, hashtags, sounds, playlists, reposts, follower and following lists, related and
trending videos, transcripts, the live state of an account, and video, account, sound, live and hashtag search.
One credit per item returned. Empty results and errors are free. No TikTok login.

- Site and docs: https://tikdataapi.com/docs
- API: `https://api.tikdataapi.com` (OpenAPI 3.1: [openapi.yaml](openapi.yaml), also at https://api.tikdataapi.com/openapi.yaml)
- Hosted MCP server: `https://api.tikdataapi.com/mcp` (Streamable HTTP, OAuth or `x-api-key`)
- Status, checked every minute from outside: https://tikdataapi.com/status
- Docs for agents: https://tikdataapi.com/llms.txt

Not affiliated with TikTok or ByteDance. Public data only, as a logged-out visitor of tiktok.com sees it.
No write endpoints.

## MCP

Claude Code, as a plugin: the server plus a skill that teaches the batch reads and the cost rules:

```bash
claude plugin marketplace add tikdataapi/tikdataapi
claude plugin install tikdataapi@tikdataapi
```

Or the server on its own, in any MCP client:

```bash
claude mcp add --transport http tikdataapi https://api.tikdataapi.com/mcp
```

The server signs you in with OAuth on first use. Clients without OAuth pass a key instead:

```json
{
  "mcpServers": {
    "tikdataapi": {
      "url": "https://api.tikdataapi.com/mcp",
      "headers": { "x-api-key": "tt_live_..." }
    }
  }
}
```

Stdio-only clients can bridge with `mcp-remote`:

```json
{
  "mcpServers": {
    "tikdataapi": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://api.tikdataapi.com/mcp", "--header", "x-api-key:${TIKDATAAPI_KEY}"],
      "env": { "TIKDATAAPI_KEY": "tt_live_..." }
    }
  }
}
```

Tools: `get_user`, `get_users`, `get_user_videos`, `get_users_videos`, `get_user_followers`,
`get_user_following`, `get_user_reposts`, `get_user_playlists`, `get_user_live`, `get_video`, `get_videos`,
`get_related_videos`, `get_video_transcript`, `get_comments`, `get_comment_replies`, `get_hashtag`,
`get_hashtag_videos`, `get_music`, `get_music_videos`, `get_playlist_videos`, `get_trending_videos`,
`search_videos`, `search_users`, `search_music`, `search_live`, `search_hashtags`, `get_balance`.
All read-only. Listed on the official MCP Registry as `com.tikdataapi/tikdataapi`.

## REST

```bash
curl "https://api.tikdataapi.com/v1/users/tiktok/videos?count=10" \
  -H "x-api-key: tt_live_..."
```

Every response carries `credits_charged` and `balance_remaining`. Pages return `next_cursor`; pass it back as `cursor`.

## SDKs

TypeScript, `npm install tikdataapi`:

```ts
import { tikdataapi } from 'tikdataapi';
const api = tikdataapi({ apiKey: process.env.TIKDATAAPI_KEY! });
const { data } = await api.getUserVideos({ path: { user: 'tiktok' }, query: { count: 10 } });
```

Python, `pip install tikdataapi`:

```python
from tikdataapi import AuthenticatedClient
from tikdataapi.api.search import search_videos
client = AuthenticatedClient(base_url="https://api.tikdataapi.com", token=KEY, prefix="", auth_header_name="x-api-key")
page = search_videos.sync(client=client, query="street food", count=12)
```

The TypeScript client has **no runtime dependencies**; `npm install tikdataapi` pulls one package.

Both are generated from [openapi.yaml](openapi.yaml) by [sdk/generate.sh](sdk/generate.sh); the source
is in [sdk/typescript](sdk/typescript) and [sdk/python](sdk/python). Nothing in them is hand-written
except the small wrapper in `sdk/typescript/src/index.ts` and the READMEs, so an API change means
regenerating rather than editing.

## Framework packages

Installable tools for agent frameworks. Each one carries the credit cost in every tool description, so
the model can see what a plan costs before it runs it, and each takes a `max_results` cap so one agent
step cannot empty the balance.

| Package | Install | Source |
|---|---|---|
| LangChain and LangGraph | `pip install langchain-tikdataapi` | [packages/langchain](packages/langchain) |
| LlamaIndex | `pip install llama-index-tools-tikdataapi` | [packages/llama-index](packages/llama-index) |
| n8n | community node `n8n-nodes-tikdataapi` | [packages/n8n](packages/n8n) |
| Claude Code | `claude plugin install tikdataapi@tikdataapi` | [plugins/tikdataapi](plugins/tikdataapi) |

For anything else, see [examples/](examples/): CrewAI, the Vercel AI SDK, and the OpenAI Agents SDK.
An agent that speaks MCP needs none of them.

## Pricing

1,000 free credits with no card. Prepaid credit packs from $10 to $600 ($0.125 to $0.06 per 1,000 credits).
Credits never expire. No per-call minimum. Details: https://tikdataapi.com/#pricing

## Support

hello@tikdataapi.com. Security reports: https://tikdataapi.com/.well-known/security.txt
