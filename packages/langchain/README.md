# langchain-tikdataapi

LangChain tools for [tikdataapi.com](https://tikdataapi.com): read-only public TikTok data.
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
pip install langchain-tikdataapi
```

## Use

```python
from langchain_tikdataapi import TikdataapiToolkit

# Reads TIKDATAAPI_KEY from the environment.
tools = TikdataapiToolkit.from_api_key().get_tools()
```

With an agent:

```python
from langchain.agents import create_agent
from langchain_tikdataapi import TikdataapiToolkit

agent = create_agent(
    "anthropic:claude-opus-5",
    tools=TikdataapiToolkit.from_api_key(max_results=25).get_tools(),
)
result = agent.invoke({"messages": [{"role": "user", "content": "What did @nba post this week, and how did people react?"}]})
```

One tool on its own:

```python
from langchain_tikdataapi import GetUserVideos, TikdataapiClient

videos = GetUserVideos(client=TikdataapiClient())
print(videos.invoke({"user": "nba", "count": 10}))
```

## Tools

The names are the tools of the hosted MCP server with a `tiktok_` prefix, so they stay unique next to the
tools of other toolkits.

| Tool | Reads | Credits |
|---|---|---|
| `tiktok_get_user` | One profile, by username or `sec_uid` | 1 |
| `tiktok_get_users` | Up to 100 profiles in one call, by username | 1 per profile |
| `tiktok_get_user_videos` | The videos of an account: pinned first, then newest first | 0.25 per video |
| `tiktok_get_users_videos` | The newest 1 to 16 videos of up to 20 accounts in one call | 0.25 per video |
| `tiktok_get_user_followers` | The accounts that follow an account, newest first | 0.25 per profile |
| `tiktok_get_user_following` | The accounts an account follows, newest first | 0.25 per profile |
| `tiktok_get_user_reposts` | The videos an account reposted | 0.25 per video |
| `tiktok_get_user_playlists` | The playlists an account made | 0.25 per playlist |
| `tiktok_get_user_live` | Whether an account is live now, with its room | 1, live or not |
| `tiktok_get_video` | One video, with its author, sound and counts | 1 |
| `tiktok_get_videos` | Up to 100 videos in one call | 1 per video |
| `tiktok_get_related_videos` | The videos TikTok shows next to a video: one page of up to 16, no cursor | 0.25 per video |
| `tiktok_get_trending_videos` | The explore feed of a logged-out visitor: up to 50, no cursor | 0.25 per video |
| `tiktok_get_video_transcript` | The transcript of a video from its subtitles: timed segments and text | 1 |
| `tiktok_get_comments` | The comments of a video: pinned first, then the most relevant | 0.25 per comment |
| `tiktok_get_videos_comments` | 1 to 50 comments of each of up to 20 videos in one call | 0.25 per comment |
| `tiktok_get_comment_replies` | The replies to one comment, oldest first | 0.25 per reply |
| `tiktok_get_hashtag` | One hashtag with its counts of videos and views | 1 |
| `tiktok_get_hashtag_videos` | The videos of a hashtag, in the order of the hashtag page | 0.25 per video |
| `tiktok_get_music` | One sound (music) by id, with the number of videos that use it | 1 |
| `tiktok_get_music_videos` | The videos that use a sound, in the order of the sound page | 0.25 per video |
| `tiktok_get_playlist_videos` | The videos of a playlist, in its order | 0.25 per video |
| `tiktok_search_videos` | The videos that the general ("Top") search of TikTok finds for a query | 0.25 per video |
| `tiktok_search_users` | The accounts that the account search of TikTok finds for a query, as short profiles | 0.25 per profile |
| `tiktok_search_music` | The sounds that the sound search of TikTok finds for a query, as short sounds | 0.25 per sound |
| `tiktok_search_live` | The live rooms that the live search of TikTok finds for a query | 0.25 per room |
| `tiktok_search_hashtags` | The hashtags of the videos of the general search for a query, most used first: up to 30, no cursor | 0.25 per hashtag |
| `tiktok_get_balance` | Credits left and rate limit | free |

Empty results and failed requests cost nothing: a private account, a video with comments turned off, a deleted
video, a search with no result. A repeated read inside the cache window costs half.
Every response carries `credits_charged` and `balance_remaining`, so the model can see the budget shrink
and stop on its own.

A `user` is a username, with or without the `@`, or a `sec_uid`. Video and comment ids are strings of digits.
In an entry of a follower or following list the counts may be rounded; `tiktok_get_user` gives the exact ones.
An entry of `tiktok_search_users` is a short profile: the follower count is rounded, and there is no following
count, video count or private flag; `tiktok_get_user` or `tiktok_get_users` gives the full profile.
A sound and a playlist are read by their numeric id (up to 25 digits): the number at the end of the address
of the sound, `music.id` of a video, or the `id` of an entry of `tiktok_get_user_playlists`. The count of videos
of a sound is rounded by TikTok. `tiktok_get_related_videos` and `tiktok_get_trending_videos` have no next page.
`tiktok_get_user_live` costs 1 credit whether the account is live or not; when it is not, `live` is false and
the room fields are absent. `tiktok_get_video_transcript` takes an optional `lang` (`eng-US` or `eng`); a video
with no subtitles is a `not_found` with reason `unavailable`, free.
`tiktok_get_videos_comments` gives one entry per video, in input order. A video with no comments is an empty
list, free; a video that could not be read is listed in `errors`, free. To read more of one video, pass the
`next_cursor` of its entry as `cursor` to `tiktok_get_comments`.
`tiktok_search_hashtags` reads about 24 videos of the general search and ranks their hashtags by `result_videos`
(how many of those videos use the hashtag), then `result_plays` (the sum of their plays). These counts are of
those videos only, not the totals of TikTok: `tiktok_get_hashtag` gives those. `count` is 1 to 30, default 10, and
there is no next page.
Not known yet: how deep TikTok lets a follower list or a search be read, and what it gives for a private
account or a hidden following list.

## Spending guards

`max_results` caps the page size of every paging tool, the videos for each account in
`tiktok_get_users_videos` and the comments for each video in `tiktok_get_videos_comments`, so one agent step
cannot ask for more than you allow:

```python
toolkit = TikdataapiToolkit.from_api_key(max_results=25)
```

Narrow the surface with `include` or `exclude`:

```python
toolkit = TikdataapiToolkit.from_api_key(include=["tiktok_get_user", "tiktok_get_user_videos", "tiktok_get_balance"])
```

## Errors

A failure the model can act on — no credits, not found (with a `reason`: nonexistent, banned, private,
removed, unavailable), a bad argument — comes back as JSON with `error.code`, so the model can change plan.
None of those are charged.
A missing or revoked key raises `TikdataapiAuthError`, because no model can repair it.
Rate limits and upstream faults raise `TikdataapiError`, so your framework's retry policy sees them.

## MCP instead

An agent that speaks MCP needs no package. Connect the hosted server:

```bash
claude mcp add --transport http tikdataapi https://api.tikdataapi.com/mcp
```

It signs in with OAuth on first use. Its registry name is `com.tikdataapi/tikdataapi`.

## Keys and pricing

Get a key at [tikdataapi.com/dashboard](https://tikdataapi.com/dashboard). 1,000 credits to start, no card.
Prepaid packs from $10; credits never expire. Live status: [tikdataapi.com/status](https://tikdataapi.com/status).

MIT licensed.
