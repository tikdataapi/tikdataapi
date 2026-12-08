# tikdataapi

Typed TypeScript client for [tikdataapi.com](https://tikdataapi.com), the read-only API for public TikTok data.
Generated from the API's OpenAPI document, so every endpoint, parameter and response type is here.
No TikTok login: you get what a logged-out visitor of tiktok.com sees. Not affiliated with TikTok or ByteDance.

```bash
npm install tikdataapi
```

```ts
import { tikdataapi } from 'tikdataapi';

const api = tikdataapi({ apiKey: process.env.TIKDATAAPI_KEY! });

const { data: profile } = await api.getUser({ path: { user: 'tiktok' } });
console.log(profile?.data.followers, profile?.credits_charged);

const { data: page } = await api.getUserVideos({ path: { user: 'tiktok' }, query: { count: 10 } });
for (const v of page?.data ?? []) console.log(v.id, v.plays, v.description);

const { data: comments } = await api.getComments({ path: { id: '7106594312292453675' }, query: { count: 20 } });
for (const c of comments?.data ?? []) console.log(c.author.username, c.text);

const { data: many } = await api.getUsers({ body: { usernames: ['tiktok', 'nba', 'espn'] } });
console.log(many?.items, many?.errors);

const { data: found } = await api.searchVideos({ query: { query: 'street food', count: 12 } });
for (const v of found?.data ?? []) console.log(v.id, v.author.username, v.plays);

const { data: accounts } = await api.searchUsers({ query: { query: 'cooking', count: 10 } });
for (const u of accounts?.data ?? []) console.log(u.username, u.followers, u.verified);

const { data: followers } = await api.getUserFollowers({ path: { user: 'tiktok' }, query: { count: 30 } });
for (const u of followers?.data ?? []) console.log(u.username, u.followers);

const { data: following } = await api.getUserFollowing({ path: { user: 'tiktok' }, query: { count: 30 } });
for (const u of following?.data ?? []) console.log(u.username);

const { data: sound } = await api.getMusic({ path: { id: '6696419263248336898' } });
console.log(sound?.data.title, sound?.data.videos);

const { data: soundVideos } = await api.getMusicVideos({ path: { id: '6696419263248336898' }, query: { count: 30 } });
for (const v of soundVideos?.data ?? []) console.log(v.id, v.author.username);

const { data: lists } = await api.getUserPlaylists({ path: { user: 'tiktok' } });
for (const p of lists?.data ?? []) {
  const { data: inList } = await api.getPlaylistVideos({ path: { id: p.id } });
  console.log(p.name, inList?.items);
}

const { data: reposts } = await api.getUserReposts({ path: { user: 'tiktok' }, query: { count: 16 } });
const { data: related } = await api.getRelatedVideos({ path: { id: '7708543740230536461' } });
const { data: trending } = await api.getTrendingVideos({ query: { count: 16 } });
console.log(reposts?.items, related?.items, trending?.items);

const { data: sounds } = await api.searchMusic({ query: { query: 'lofi', count: 12 } });
for (const m of sounds?.data ?? []) console.log(m.id, m.title, m.author);

const { data: rooms } = await api.searchLive({ query: { query: 'cooking' } });
for (const r of rooms?.data ?? []) console.log(r.room_id, r.author.username, r.viewers);

const { data: live } = await api.getUserLive({ path: { user: 'tiktok' } });
console.log(live?.data.live, live?.data.title);

const { data: transcript } = await api.getVideoTranscript({ path: { id: '7708543740230536461' }, query: { lang: 'eng' } });
console.log(transcript?.data.language, transcript?.data.text);

const { data: tags } = await api.searchHashtags({ query: { query: 'street food', count: 10 } });
for (const h of tags?.data ?? []) console.log(h.name, h.result_videos, h.result_plays);
```

Every call returns `{ data, error, response }`. On a non-2xx status `data` is undefined and `error` holds the
API error with its `code` (`no_credits`, `not_found`, `rate_limited`, ...). Works in Node 18+, Bun, Deno,
browsers and edge runtimes; it uses `fetch`.

Methods: `getMe`, `listPacks`, `createCheckout`, `getUser`, `getUsers`, `getUserVideos`, `getUsersVideos`,
`getUserFollowers`, `getUserFollowing`, `getUserReposts`, `getUserPlaylists`, `getUserLive`, `getVideo`,
`getVideos`, `getRelatedVideos`, `getTrendingVideos`, `getVideoTranscript`, `getComments`, `getVideosComments`,
`getCommentReplies`, `getHashtag`, `getHashtagVideos`, `getMusic`, `getMusicVideos`, `getPlaylistVideos`,
`searchVideos`, `searchUsers`, `searchMusic`, `searchLive`, `searchHashtags`.
Pagination: pass `next_cursor` from a page back as `query.cursor`. A `user` is a username (with or without `@`)
or a `sec_uid`.

`searchVideos` is the general ("Top") search of TikTok, videos only. `searchUsers` is the account search of
TikTok (the "Users" tab); each entry is a short profile (`UserSummary`) with a rounded follower count.
`getUserFollowers` and `getUserFollowing` give the follower and following lists of an account; the counts in
these entries may be rounded, and `getUser` (or `getUsers`, up to 100) gives the full, exact profile.
`getMusic` reads a sound by its id (`MusicDetail`; its count of videos is rounded by TikTok), `getMusicVideos`
the videos that use it. `getUserPlaylists` gives the playlists of an account (`Playlist`), `getPlaylistVideos`
the videos of one. `getRelatedVideos` (one page of up to 16) and `getTrendingVideos` (up to 50) have no cursor
and no next page.
`searchMusic` is the sound search of TikTok (the "Sounds" tab; short sounds, `MusicSummary`), `searchLive` its
live search (the "LIVE" tab; `LiveRoom`). `getUserLive` says whether an account is live now (`LiveRoom`, with
`live: false` and no room fields when it is not; 1 credit either way). `getVideoTranscript` gives the
transcript of a video from its subtitles (`Transcript`: timed segments and the whole text); `lang` picks a
language (`eng-US` or `eng`), and a video with no subtitles is a `not_found` with reason `unavailable`, free.
There are no stream addresses or video files.
`searchHashtags` gives the hashtags for a query, most used first (`HashtagSummary`). TikTok gives a logged-out
visitor no hashtag search, so it reads about 24 videos of the general search and ranks their hashtags by
`result_videos` (how many of those videos use the hashtag), then `result_plays` (the sum of their plays). These
counts are of those videos only, not the totals of TikTok: `getHashtag` gives those. `count` is 1 to 30, default
10, and there is no cursor and no next page.
There are none of the filters or the sorting of the Videos tab of search (TikTok ignores them for a logged-out
visitor), and no liked videos.

Docs: https://tikdataapi.com/docs. API reference: https://tikdataapi.com/reference.
