# n8n-nodes-tikdataapi

An [n8n](https://n8n.io) community node for [tikdataapi.com](https://tikdataapi.com): read-only public TikTok
data. Profiles, the videos of an account, its reposts, playlists, followers and following, whether it is live,
videos, transcripts, related and trending videos, comments, replies, hashtags, sounds and their videos, the
videos of a playlist, and video, account, sound, live and hashtag search.

Read-only by design. No posting, no likes, no direct messages, no private data, and no TikTok login: the node
reads what a logged-out visitor of tiktok.com sees. That includes the general ("Top") search of TikTok, videos
only, its account search (the "Users" tab), its sound and live search (the "Sounds" and "LIVE" tabs), and the
follower and following lists of an account. TikTok gives a logged-out visitor no hashtag search, so hashtag
search ranks the hashtags of the videos of the general search. It does not include the filters and sorting of
the Videos tab of search (TikTok ignores them for a logged-out visitor), liked videos, video files or the
streams of live rooms.
Not affiliated with TikTok or ByteDance.

## Install

In n8n: **Settings → Community nodes → Install**, then enter `n8n-nodes-tikdataapi`.

Self-hosted, by hand:

```bash
npm install n8n-nodes-tikdataapi
```

## Credentials

Get a key at [tikdataapi.com/dashboard](https://tikdataapi.com/dashboard). New keys start with 1,000 free credits
and no card. In n8n add a **tikdataapi API** credential and paste the key. The credential test calls
`/v1/me`, which is free and reports the balance, so a green tick also proves the key has credits.

## Operations

Each operation has the name of the matching tool of the hosted MCP server, so a flow and an agent speak of the
same reads.

**User**

| Operation | MCP tool | Reads | Credits |
|---|---|---|---|
| Get | `get_user` | One profile, by username or sec_uid | 1 |
| Get Many | `get_users` | Up to 100 profiles in one request, by username | 1 per profile found |
| Get Videos | `get_user_videos` | The videos of an account: pinned first, then newest first | 0.25 per video |
| Get Videos of Many | `get_users_videos` | The newest 1 to 16 videos of up to 20 accounts in one request; one item per account | 0.25 per video |
| Get Followers | `get_user_followers` | The accounts that follow an account, newest first | 0.25 per profile |
| Get Following | `get_user_following` | The accounts an account follows, newest first | 0.25 per profile |
| Get Reposts | `get_user_reposts` | The videos an account reposted | 0.25 per video |
| Get Playlists | `get_user_playlists` | The playlists an account made | 0.25 per playlist |
| Get Live State | `get_user_live` | Whether an account is live now, with its room | 1, live or not |

**Video**

| Operation | MCP tool | Reads | Credits |
|---|---|---|---|
| Get | `get_video` | One video by id, with its author, sound and counts | 1 |
| Get Many | `get_videos` | Up to 100 videos in one request | 1 per video found |
| Get Related | `get_related_videos` | The videos TikTok shows next to a video: one read of up to 16, no next page | 0.25 per video |
| Get Trending | `get_trending_videos` | The explore feed of a logged-out visitor: one read of up to 50, no next page | 0.25 per video |
| Get Transcript | `get_video_transcript` | The transcript of a video from its subtitles: timed segments and text; optional **Language** | 1 |
| Get Comments | `get_comments` | The comments of a video: pinned first, then the most relevant | 0.25 per comment |
| Get Comments of Many | `get_videos_comments` | 1 to 50 comments of each of up to 20 videos in one request; one item per video | 0.25 per comment |
| Get Comment Replies | `get_comment_replies` | The replies to one comment, oldest first | 0.25 per reply |

**Hashtag**

| Operation | MCP tool | Reads | Credits |
|---|---|---|---|
| Get | `get_hashtag` | One hashtag with its counts of videos and views | 1 |
| Get Videos | `get_hashtag_videos` | The videos of a hashtag, in the order of the hashtag page | 0.25 per video |

**Music**

| Operation | MCP tool | Reads | Credits |
|---|---|---|---|
| Get | `get_music` | One sound by id, with the number of videos that use it (rounded by TikTok) | 1 |
| Get Videos | `get_music_videos` | The videos that use a sound, in the order of the sound page | 0.25 per video |

**Playlist**

| Operation | MCP tool | Reads | Credits |
|---|---|---|---|
| Get Videos | `get_playlist_videos` | The videos of a playlist, in its order | 0.25 per video |

**Search**

| Operation | MCP tool | Reads | Credits |
|---|---|---|---|
| Search Videos | `search_videos` | The videos that the general ("Top") search of TikTok finds for a query, in its order | 0.25 per video |
| Search Accounts | `search_users` | The accounts that the account search of TikTok finds for a query, as short profiles, in its order | 0.25 per profile |
| Search Sounds | `search_music` | The sounds that the sound search of TikTok finds for a query, as short sounds, in its order | 0.25 per sound |
| Search Live Rooms | `search_live` | The live rooms that the live search of TikTok finds for a query, in its order | 0.25 per room |
| Search Hashtags | `search_hashtags` | The hashtags of the videos of the general search for a query, most used first: one read of up to 30, no next page | 0.25 per hashtag |

**Account**

| Operation | MCP tool | Reads | Credits |
|---|---|---|---|
| Get Balance | `get_balance` | Credits left and the rate limit | free |

Empty results and failed requests cost nothing: a private account, a video with comments turned off, a deleted
video, a search with no result. A repeated read inside the cache window costs half.

A **User** is a username, with or without the `@`, or a `sec_uid`. The `sec_uid` stays the same when the
account changes its username. A **Video ID** is the number at the end of the address of the video. A **Music
ID** is the number at the end of the address of the sound, or `music.id` of a video. A **Playlist ID** is the
`id` of an item of **User → Get Playlists**.

**Get Live State** costs 1 credit whether the account is live or not; when it is not, `live` is false and the
room fields are absent. **Get Transcript** with an empty **Language** gives the first speech-recognition
transcript; a video with no subtitles is a `not_found` with reason `unavailable`, free.

**Search Hashtags** reads about 24 videos of the general search and ranks their hashtags by `result_videos`
(how many of those videos use the hashtag), then `result_plays` (the sum of their plays). These counts are of
those videos only, not the totals of TikTok: **Hashtag → Get** gives those. Its **Limit** is 1 to 30, default 10.

In an item of Get Followers or Get Following the counts may be rounded; **User → Get** gives the exact ones.
An item of Search Accounts is a short profile: the follower count is rounded, and there is no following count,
video count or private flag; **User → Get** or **User → Get Many** gives the full profile.
Not known yet: how deep TikTok lets a follower list or a search be read, and what it gives for a private
account or a hidden following list.

## What the node does for you

- **One item per result.** A video list that returns 16 videos gives 16 n8n items, ready for the next node.
- **Limit means limit.** Ask for 3 and the node asks the API for 3, not for a page of 50 you then throw
  away. Every credit you spend is one you asked for.
- **Get Related**, **Get Trending** and **Search Hashtags** have no cursor: one read, with **Limit** as its size.
- **Return All** follows the cursor to the end, with a **Max Pages** stop (50 by default) so a runaway
  flow cannot empty the balance.
- **Include Response Metadata** adds `_meta` to every item with `credits_charged`, `balance_remaining`,
  `cache` and `next_cursor`, for flows that track spend. On a batch it also adds one `_errors` item that
  names the inputs that returned nothing, with the reason.
- **Skip Cache** is off by default. Turn it on only when the data must be seconds old; it costs double.

## As an AI tool

The node is marked `usableAsTool`, so an **AI Agent** node can call it directly. Give the agent the
Account → Get Balance operation as well, and it can check the budget before a large read.

An agent that speaks MCP needs no node at all. The hosted MCP server is at `https://api.tikdataapi.com/mcp`
(Streamable HTTP, OAuth or `x-api-key`), with the registry name `com.tikdataapi/tikdataapi`.

## Pricing and status

Prepaid packs from $10. Credits never expire. No per-call minimum.
Live status, checked every minute from outside the network: [tikdataapi.com/status](https://tikdataapi.com/status).

## Links

- Docs: https://tikdataapi.com/docs
- API reference: https://tikdataapi.com/reference
- Source: https://github.com/tikdataapi/tikdataapi
- Support: hello@tikdataapi.com

MIT licensed.
