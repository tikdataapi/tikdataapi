# llama-index-tools-tikdataapi

LlamaIndex tool spec for [tikdataapi.com](https://tikdataapi.com): read-only public TikTok data.
Profiles, the videos of an account, its reposts, playlists, followers and following, videos, comments,
replies, transcripts, related and trending videos, hashtags, sounds and their videos, the videos of a
playlist, whether an account is live, and video, account, sound, live and hashtag search.

Read-only by design. No posting, no likes, no direct messages, no private data, and no TikTok login: the
tools read what a logged-out visitor of tiktok.com sees. That includes the general ("Top") search of TikTok,
videos only, its account search (the "Users" tab), its sound and live search (the "Sounds" and "LIVE" tabs),
and the follower and following lists of an account. TikTok gives a logged-out visitor no hashtag search, so
hashtag search ranks the hashtags of the videos of the general search. It does not include the filters and
sorting of the Videos tab of search (TikTok ignores them for a logged-out visitor), liked videos, video files or
the streams of live rooms.
Not affiliated with TikTok or ByteDance.

```bash
pip install llama-index-tools-tikdataapi
```

## Use

```python
from llama_index.tools.tikdataapi import TikdataapiToolSpec

# Reads TIKDATAAPI_KEY from the environment.
tool_spec = TikdataapiToolSpec()
tools = tool_spec.to_tool_list()
```

With an agent:

```python
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.llms.anthropic import Anthropic
from llama_index.tools.tikdataapi import TikdataapiToolSpec

agent = FunctionAgent(
    tools=TikdataapiToolSpec(max_results=25).to_tool_list(),
    llm=Anthropic(model="claude-opus-5"),
)
print(await agent.run("What did @nba post this week, and how did people react?"))
```

One call on its own:

```python
TikdataapiToolSpec().get_user_videos("nba", count=10)
```

## Tools

The names are the names of the tools of the hosted MCP server.

| Tool | Reads | Credits |
|---|---|---|
| `get_user` | One profile, by username or `sec_uid` | 1 |
| `get_users` | Up to 100 profiles in one call, by username | 1 per profile |
| `get_user_videos` | The videos of an account: pinned first, then newest first | 0.25 per video |
| `get_users_videos` | The newest 1 to 16 videos of up to 20 accounts in one call | 0.25 per video |
| `get_user_followers` | The accounts that follow an account, newest first | 0.25 per profile |
| `get_user_following` | The accounts an account follows, newest first | 0.25 per profile |
| `get_user_reposts` | The videos an account reposted | 0.25 per video |
| `get_user_playlists` | The playlists an account made | 0.25 per playlist |
| `get_user_live` | Whether an account is live now, with its room | 1, live or not |
| `get_video` | One video, with its author, sound and counts | 1 |
| `get_videos` | Up to 100 videos in one call | 1 per video |
| `get_related_videos` | The videos TikTok shows next to a video: one page of up to 16, no cursor | 0.25 per video |
| `get_trending_videos` | The explore feed of a logged-out visitor: up to 50, no cursor | 0.25 per video |
| `get_video_transcript` | The transcript of a video from its subtitles: timed segments and text | 1 |
| `get_comments` | The comments of a video: pinned first, then the most relevant | 0.25 per comment |
| `get_videos_comments` | 1 to 50 comments of each of up to 20 videos in one call | 0.25 per comment |
| `get_comment_replies` | The replies to one comment, oldest first | 0.25 per reply |
| `get_hashtag` | One hashtag with its counts of videos and views | 1 |
| `get_hashtag_videos` | The videos of a hashtag, in the order of the hashtag page | 0.25 per video |
| `get_music` | One sound (music) by id, with the number of videos that use it | 1 |
| `get_music_videos` | The videos that use a sound, in the order of the sound page | 0.25 per video |
| `get_playlist_videos` | The videos of a playlist, in its order | 0.25 per video |
| `search_videos` | The videos that the general ("Top") search of TikTok finds for a query | 0.25 per video |
| `search_users` | The accounts that the account search of TikTok finds for a query, as short profiles | 0.25 per profile |
| `search_music` | The sounds that the sound search of TikTok finds for a query, as short sounds | 0.25 per sound |
| `search_live` | The live rooms that the live search of TikTok finds for a query | 0.25 per room |
| `search_hashtags` | The hashtags of the videos of the general search for a query, most used first: up to 30, no cursor | 0.25 per hashtag |
| `get_balance` | Credits left and rate limit | free |

Empty results and failed requests cost nothing: a private account, a video with comments turned off, a deleted
video, a search with no result. A repeated read inside the cache window costs half.
Every response carries `credits_charged` and `balance_remaining`, so the model can watch the budget
and stop on its own.

In an entry of a follower or following list the counts may be rounded; `get_user` gives the exact ones.
An entry of `search_users` is a short profile: the follower count is rounded, and there is no following count,
video count or private flag; `get_user` or `get_users` gives the full profile.
A sound and a playlist are read by their numeric id (up to 25 digits): the number at the end of the address
of the sound, `music.id` of a video, or the `id` of an entry of `get_user_playlists`. The count of videos
of a sound is rounded by TikTok. `get_related_videos` and `get_trending_videos` have no next page.
`get_user_live` costs 1 credit whether the account is live or not; when it is not, `live` is false and the
room fields are absent. `get_video_transcript` takes an optional `lang` (`eng-US` or `eng`); a video with no
subtitles is a `not_found` with reason `unavailable`, free.
`get_videos_comments` gives one entry per video, in input order. A video with no comments is an empty list,
free; a video that could not be read is listed in `errors`, free. To read more of one video, pass the
`next_cursor` of its entry as `cursor` to `get_comments`.
`search_hashtags` reads about 24 videos of the general search and ranks their hashtags by `result_videos`
(how many of those videos use the hashtag), then `result_plays` (the sum of their plays). These counts are of
those videos only, not the totals of TikTok: `get_hashtag` gives those. `count` is 1 to 30, default 10, and
there is no next page.
Not known yet: how deep TikTok lets a follower list or a search be read, and what it gives for a private
account or a hidden following list.

## Spending guards

`max_results` caps the page size of every paging tool, the videos for each account in `get_users_videos`
and the comments for each video in `get_videos_comments`:

```python
tool_spec = TikdataapiToolSpec(max_results=25)
```

Narrow the surface with the LlamaIndex argument:

```python
tools = TikdataapiToolSpec().to_tool_list(spec_functions=["get_user", "get_user_videos", "get_balance"])
```

## Errors

A failure the model can act on — no credits, not found (with a `reason`: nonexistent, banned, private,
removed, unavailable), a bad argument — comes back as a dict with `error.code`, so the model can change plan.
None of those are charged.
A missing or revoked key raises `TikdataapiAuthError`, because no model can repair it.
Rate limits and upstream faults raise `TikdataapiError`.

## MCP instead

An agent that speaks MCP needs no package. The hosted server is at `https://api.tikdataapi.com/mcp`
(Streamable HTTP, OAuth or `x-api-key`), with the registry name `com.tikdataapi/tikdataapi`.

## Keys and pricing

Get a key at [tikdataapi.com/dashboard](https://tikdataapi.com/dashboard). 1,000 credits to start, no card.
Prepaid packs from $10; credits never expire. Live status: [tikdataapi.com/status](https://tikdataapi.com/status).

MIT licensed.
