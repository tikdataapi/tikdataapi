---
name: tiktok-data
description: Read public TikTok data through the tikdataapi tools — profiles, the videos of an account, its reposts, playlists, followers and following, whether it is live, single videos and their transcripts, related and trending videos, comments, replies, hashtags, sounds and their videos, the videos of a playlist, and video, account, sound, live and hashtag search. Use when the task needs what an account posted or reposted on TikTok, who follows it, whether it is live, how a video was received, what is said in it or under it, how big a hashtag or a sound is, which videos use a sound, what is trending, or which videos, accounts, sounds, live rooms or hashtags the search of TikTok finds for some words. Says what the tools cannot read (no liked videos, no video downloads, no live streams) and how to keep a read cheap.
---

# Reading TikTok data

The `tikdataapi` MCP server reads public TikTok data. Every tool is read-only: there is no
posting, no liking, no direct messages, and no private data. It uses no TikTok login, so it reads
what a logged-out visitor of tiktok.com sees, and nothing more.

Each call spends credits from the user's balance. Read the two rules below before the first call.

## What you can read, and what you cannot

| You can read | With |
|---|---|
| A profile: nickname, bio, link, counts of followers, following, likes and videos, verified, private | `get_user`, `get_users` |
| The videos of an account: pinned first, then newest first | `get_user_videos`, `get_users_videos` |
| The accounts that follow an account, and the accounts it follows, newest first | `get_user_followers`, `get_user_following` |
| The videos an account reposted | `get_user_reposts` |
| The playlists an account made, and the videos of a playlist | `get_user_playlists`, `get_playlist_videos` |
| Whether an account is live now: room id, title, viewers now, start time | `get_user_live` |
| A video: caption, author, sound, hashtags, mentions, counts of plays, likes, comments, shares and saves | `get_video`, `get_videos` |
| The transcript of a video, from its subtitles: timed segments and the whole text | `get_video_transcript` |
| The comments of a video, and the replies to one comment | `get_comments`, `get_videos_comments`, `get_comment_replies` |
| A hashtag and the counts of its videos and views, and its videos | `get_hashtag`, `get_hashtag_videos` |
| A sound (music) by id: title, author, album, the number of videos that use it (rounded), and those videos | `get_music`, `get_music_videos` |
| The videos TikTok shows next to a video ("You may like"): one page of up to 16 | `get_related_videos` |
| The videos of the explore feed of a logged-out visitor: up to 50, no next page | `get_trending_videos` |
| The videos that the general ("Top") search of TikTok finds for some words, in its order | `search_videos` |
| The accounts that the account search of TikTok ("Users" tab) finds for some words, in its order, as short profiles | `search_users` |
| The sounds that the sound search of TikTok ("Sounds" tab) finds for some words, as short sounds | `search_music` |
| The live rooms that the live search of TikTok ("LIVE" tab) finds for some words | `search_live` |
| The hashtags for some words, most used first: the hashtags of about 24 videos of the general search, with counts of those videos only | `search_hashtags` |

You cannot read, because TikTok does not give it to a logged-out visitor, because the website of
TikTok has no such page, or because the product does not offer it:

- **The filters and the sorting of the Videos tab of search.** TikTok ignores them for a logged-out
  visitor. `search_videos` gives videos only, in the order of the "Top" tab; `search_users` gives
  accounts, in the order of the "Users" tab; `search_music` sounds; `search_live` live rooms.
- **The hashtag search of TikTok itself.** TikTok gives a logged-out visitor no hashtag search
  result. `search_hashtags` takes its place: it reads about 24 videos of the general search and ranks
  their hashtags. Its `result_videos` and `result_plays` count those videos only, not all of TikTok;
  `get_hashtag` gives the totals of a hashtag.
- **Video or sound files, and live streams.** No downloads and no stream addresses. `cover_url` and
  `avatar_url` are signed addresses that stop working after some days; do not give them to the user
  as lasting links.
- **A transcript of a video with no subtitles.** `get_video_transcript` gives a `not_found` with
  reason `unavailable`, free. Most transcripts come from the speech recognition of TikTok (`source`
  `ASR`) and can have errors.
- **The videos of a private account.** Its profile comes back with `private: true`; its video list
  is empty and free.
- Liked videos (private by default), saved videos, the personal For You feed of an account, and
  direct messages. `get_trending_videos` is the feed of a logged-out visitor, the same
  for everyone.

When the user asks for one of these, say that the tools cannot read it, and offer what is near it:
for "the newest videos about cooking", say that search cannot be sorted by date, and offer
`search_videos` in the order of TikTok, sorted afterwards by `created_at`, or the videos of a hashtag
such as `cooking` (`get_hashtag_videos`).

Not known yet: how many pages of one search TikTok gives (two reads of one search can also differ a
little), how deep a follower or following list can
be read, and what TikTok gives for a private account or for an account that hides the accounts it
follows. If a list ends early or comes back empty, say so; do not guess the rest.

## Finding the starting point

- A **user** is a username, with or without the `@`, or the account's `sec_uid`. The `sec_uid`
  stays the same when the username changes, so use it to follow one account over time.
- A **video id** is the number at the end of the video address:
  `https://www.tiktok.com/@nba/video/7106594312292453675` → `7106594312292453675`.
  A short link (`vm.tiktok.com/...`, `tiktok.com/t/...`) has no id in it: ask the user to open it
  and paste the full address.
- A **hashtag** is its name with or without the `#`, in any case: `fyp`, `#BookTok`.
- A **sound** (music) id is the number at the end of the sound address
  (`https://www.tiktok.com/music/Halo-6696419263248336898` → `6696419263248336898`), or `music.id`
  of a video.
- A **playlist** id is the `id` of an entry of `get_user_playlists`.
- A caption gives more starting points: `mentions` holds usernames and `hashtags` holds hashtag
  names.
- With no starting point, `search_videos`, `search_users` or `search_hashtags` finds one: give it the words the user
  would type in the search box of TikTok (1 to 100 characters), then read on from the authors,
  hashtags and ids of the videos, or from the usernames of the accounts, it finds.

## Rule 1: batch, never loop

`get_users` takes up to 100 usernames and `get_videos` up to 100 video ids, each in one request.
`get_users_videos` takes up to 20 accounts and gives the newest `count` videos of each (default 3,
at most 16). `get_videos_comments` takes up to 20 video ids and gives the first `count` comments of
each (default 20, at most 50). Ten single reads cost the same credits as one batch of ten but take
ten round trips and ten rate-limit slots.

```
get_users(usernames=["tiktok", "nba", "espn"])                  # one call
get_videos(ids=["7106594312292453675", "7106594312292453676"])  # one call
get_users_videos(users=["tiktok", "nba"], count=3)              # newest 3 videos of each, one call
get_videos_comments(ids=["7106594312292453675", "7106594312292453676"], count=20)  # comments of each, one call
```

Reach for a single `get_user`, `get_video`, `get_user_videos` or `get_comments` only when there is genuinely one
subject.

## Rule 2: ask for what you need

`count` decides the bill. The defaults: `search_users` and `search_hashtags` 10, `search_videos`,
`search_music` and `search_live` 12, `get_user_videos`,
`get_user_reposts`, `get_related_videos` and `get_trending_videos` 16, `get_comments`,
`get_videos_comments` (for each video), `get_comment_replies` and `get_user_playlists` 20, `get_hashtag_videos`, `get_music_videos`,
`get_playlist_videos`, `get_user_followers` and `get_user_following` 30; the most is 50 (16 for
`get_related_videos`, 30 for `search_hashtags`). A follower list can be very long: never page through a whole one unless the
user asked for it and `get_balance` says the budget covers it. Start small and page with
`next_cursor` only while the answer is still missing.

`fresh=true` reads TikTok again and costs double for an item that has a cached copy. Leave it off
unless the data must be seconds old — a cached read costs half.

## Costs

| Tool | Cost |
|---|---|
| `get_user`, `get_users` | 1 credit per profile |
| `get_video`, `get_videos` | 1 credit per video |
| `get_hashtag`, `get_music` | 1 credit |
| `get_user_live` | 1 credit, live or not |
| `get_video_transcript` | 1 credit |
| `get_user_followers`, `get_user_following`, `search_users` | 0.25 credit per profile |
| `get_user_videos`, `get_users_videos`, `get_user_reposts`, `get_related_videos`, `get_trending_videos`, `get_hashtag_videos`, `get_music_videos`, `get_playlist_videos`, `search_videos` | 0.25 credit per video |
| `get_comments`, `get_videos_comments`, `get_comment_replies` | 0.25 credit per comment or reply |
| `get_user_playlists` | 0.25 credit per playlist |
| `search_music` | 0.25 credit per sound |
| `search_live` | 0.25 credit per live room |
| `search_hashtags` | 0.25 credit per hashtag |
| `get_balance` | free |

Empty results and failed requests are free: a private account, a video with comments turned off, a
deleted video, a search with no result. Every response carries `credits_charged` and `balance_remaining` — watch the second
one and tell the user before a large read empties it.

Before a job that could run to thousands of results, call `get_balance` and say what the plan will
cost.

## Choosing the tool

| The question | The tool |
|---|---|
| Who is this account? | `get_user`, or `get_users` for several |
| What did this account post? | `get_user_videos` |
| What did these accounts post lately? | `get_users_videos` |
| Who follows this account? Whom does it follow? | `get_user_followers`, `get_user_following` — the counts in these entries may be rounded; `get_user` gives the exact ones |
| How did this video do? | `get_video`, or `get_videos` for several |
| What do people say about this video? | `get_comments` |
| What do people say about these videos? | `get_videos_comments`, then `get_comments` with the `next_cursor` of a video for more |
| What is the conversation under one comment? | `get_comment_replies` with the video id and the comment id |
| How big is this hashtag? | `get_hashtag` |
| Which videos carry this hashtag? | `get_hashtag_videos` — popular ones first, not the newest |
| How big is this sound? Which videos use it? | `get_music`, `get_music_videos` — popular ones first |
| What did this account repost? | `get_user_reposts` |
| Which playlists did this account make? What is in one? | `get_user_playlists`, then `get_playlist_videos` with its `id` |
| What is like this video? | `get_related_videos` |
| What is trending now? | `get_trending_videos` — a new set after the 2-minute cache window, with no cursor |
| What is said in this video? | `get_video_transcript` — `lang` picks a language (`eng-US` or `eng`); `languages` lists them |
| Is this account live now? | `get_user_live` — `live` false and no room fields when it is not |
| Which videos are about these words? | `search_videos` — in the order of the "Top" tab of TikTok |
| Which accounts match these words? | `search_users` — short profiles with a rounded follower count; `get_users` gives the full, exact profiles |
| Which sounds match these words? | `search_music` — short sounds; `get_music` gives the full sound, `get_music_videos` its videos |
| Who is live about these words? | `search_live` — rooms with viewers now; the cache window is 1 minute |
| Which hashtags go with these words? | `search_hashtags` — most used first among about 24 videos of the general search; `get_hashtag` gives the totals of one, `get_hashtag_videos` its videos |
| How much budget is left? | `get_balance` |

A comment's `replies` field says how many replies it has; read them only when that number is not 0.

## Paging

A response with `next_cursor` has more. Pass it back as `cursor` to continue. `get_related_videos`,
`get_trending_videos` and `search_hashtags` have no cursor and no next page. A page can hold fewer
items than `count` when TikTok sends fewer; the cursor then continues with no gap. No `next_cursor`
means the end. A page you have already read costs half when you read it again inside the cache
window, so re-reading a page to re-check something is cheap; fetching a new page is not.

## When a call fails

Failures are free. Read `error.code` and act on it:

| Code | Meaning | Do |
|---|---|---|
| `no_credits` | the balance is empty | stop and tell the user to top up at https://tikdataapi.com/dashboard |
| `not_found` | the object is not there; `reason` says why: `nonexistent`, `banned`, `private`, `removed`, `unavailable` | say so with the reason; do not retry |
| `bad_request` | a bad id, count or cursor | fix the argument; a video id is digits only |
| `rate_limited` | the per-account rate limit | wait the `Retry-After` seconds, then retry once |
| `busy`, `upstream_rate_limited`, `upstream_error` | our readers are busy, or TikTok refused for a moment | wait a few seconds, retry once, then report it |
| `invalid_key`, `missing_key` | the key is unknown or revoked | stop; the user must fix the key |

In a batch, the inputs that returned nothing are listed in `errors`, each with its `code` and
`reason`; the found ones are in `data`, in input order.

## Reporting

Name a video by its author's username and its date (`created_at`), and link it with its `url`
(`https://www.tiktok.com/@<username>/video/<id>`). Link a profile as
`https://www.tiktok.com/@<username>`. Counts change fast: give them with the time they were read
(`collected_at`), and say when a figure came from a cached read (`"cache": "hit"`) if the user is
asking about something happening right now.
