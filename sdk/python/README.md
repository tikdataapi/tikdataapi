# tikdataapi (Python)

Typed Python client for [tikdataapi.com](https://tikdataapi.com), the read-only API for public TikTok data.
Generated from the API's OpenAPI document with `openapi-python-client`; the package lives in `tikdataapi/`.
No TikTok login: you get what a logged-out visitor of tiktok.com sees. Not affiliated with TikTok or ByteDance.

```bash
pip install tikdataapi
```

```python
import os

from tikdataapi import AuthenticatedClient
from tikdataapi.api.music import get_music, get_music_videos
from tikdataapi.api.playlists import get_playlist_videos
from tikdataapi.api.search import (
    search_hashtags,
    search_live,
    search_music,
    search_users,
    search_videos,
)
from tikdataapi.api.users import (
    get_user,
    get_user_followers,
    get_user_following,
    get_user_live,
    get_user_playlists,
    get_user_reposts,
    get_user_videos,
    get_users,
)
from tikdataapi.api.videos import (
    get_comments,
    get_related_videos,
    get_trending_videos,
    get_video_transcript,
)
from tikdataapi.models import (
    CommentPage,
    GetUsersBody,
    HashtagSummaryPage,
    LiveRoomPage,
    LiveRoomResponse,
    MusicResponse,
    MusicSummaryPage,
    PlaylistPage,
    TranscriptResponse,
    UserBatch,
    UserPage,
    UserResponse,
    UserSummaryPage,
    VideoPage,
)

client = AuthenticatedClient(
    base_url="https://api.tikdataapi.com",
    token=os.environ["TIKDATAAPI_KEY"],
    prefix="",
    auth_header_name="x-api-key",
)

profile = get_user.sync("tiktok", client=client)
if isinstance(profile, UserResponse):
    print(profile.data.followers, profile.credits_charged)

page = get_user_videos.sync("tiktok", client=client, count=10)
if isinstance(page, VideoPage):
    for v in page.data:
        print(v.id, v.plays, v.description)

comments = get_comments.sync("7106594312292453675", client=client, count=20)
if isinstance(comments, CommentPage):
    for c in comments.data:
        print(c.author.username, c.text)

many = get_users.sync(client=client, body=GetUsersBody(usernames=["tiktok", "nba", "espn"]))
if isinstance(many, UserBatch):
    print(many.items, many.errors)

found = search_videos.sync(client=client, query="street food", count=12)
if isinstance(found, VideoPage):
    for v in found.data:
        print(v.id, v.author.username, v.plays)

accounts = search_users.sync(client=client, query="cooking", count=10)
if isinstance(accounts, UserSummaryPage):
    for u in accounts.data:
        print(u.username, u.followers, u.verified)

followers = get_user_followers.sync("tiktok", client=client, count=30)
if isinstance(followers, UserPage):
    for u in followers.data:
        print(u.username, u.followers)

following = get_user_following.sync("tiktok", client=client, count=30)
if isinstance(following, UserPage):
    for u in following.data:
        print(u.username)

sound = get_music.sync("6696419263248336898", client=client)
if isinstance(sound, MusicResponse):
    print(sound.data.title, sound.data.videos)

sound_videos = get_music_videos.sync("6696419263248336898", client=client, count=30)
if isinstance(sound_videos, VideoPage):
    for v in sound_videos.data:
        print(v.id, v.author.username)

lists = get_user_playlists.sync("tiktok", client=client)
if isinstance(lists, PlaylistPage):
    for p in lists.data:
        in_list = get_playlist_videos.sync(p.id, client=client)
        if isinstance(in_list, VideoPage):
            print(p.name, in_list.items)

reposts = get_user_reposts.sync("tiktok", client=client, count=16)
related = get_related_videos.sync("7708543740230536461", client=client)
trending = get_trending_videos.sync(client=client, count=16)

sounds = search_music.sync(client=client, query="lofi", count=12)
if isinstance(sounds, MusicSummaryPage):
    for m in sounds.data:
        print(m.id, m.title, m.author)

rooms = search_live.sync(client=client, query="cooking")
if isinstance(rooms, LiveRoomPage):
    for r in rooms.data:
        print(r.room_id, r.author.username, r.viewers)

live = get_user_live.sync("tiktok", client=client)
if isinstance(live, LiveRoomResponse):
    print(live.data.live, live.data.title)

transcript = get_video_transcript.sync("7708543740230536461", client=client, lang="eng")
if isinstance(transcript, TranscriptResponse):
    print(transcript.data.language, transcript.data.text)

tags = search_hashtags.sync(client=client, query="street food", count=10)
if isinstance(tags, HashtagSummaryPage):
    for h in tags.data:
        print(h.name, h.result_videos, h.result_plays)
```

Modules: `api.users` (`get_user`, `get_users`, `get_user_videos`, `get_users_videos`, `get_user_followers`,
`get_user_following`, `get_user_reposts`, `get_user_playlists`, `get_user_live`), `api.videos` (`get_video`,
`get_videos`, `get_related_videos`, `get_trending_videos`, `get_video_transcript`, `get_comments`,
`get_videos_comments`, `get_comment_replies`), `api.hashtags` (`get_hashtag`, `get_hashtag_videos`), `api.music` (`get_music`,
`get_music_videos`), `api.playlists` (`get_playlist_videos`), `api.search` (`search_videos`, `search_users`,
`search_music`, `search_live`, `search_hashtags`), `api.account` (`get_me`) and
`api.billing` (`list_packs`, `create_checkout`).
A `user` is a username (with or without `@`) or a `sec_uid`.

Each operation module has `sync`, `sync_detailed`, `asyncio` and `asyncio_detailed`. The `_detailed` forms
return the status code and headers too. The plain forms return the parsed body: on a 200 the model of the
answer (`UserResponse`, `VideoPage`, `CommentPage`, `UserBatch`, ...), on an error status an `Error` model
with the `code`, and `None` on a status the API reference does not list. Check the type with `isinstance`, as
above. Pagination: pass `next_cursor` from a page back as `cursor`.

`search_videos` is the general ("Top") search of TikTok, videos only. `search_users` is the account search of
TikTok (the "Users" tab); each entry is a short profile (`UserSummary`) with a rounded follower count.
`get_user_followers` and `get_user_following` give the follower and following lists of an account; the counts
in these entries may be rounded, and `get_user` (or `get_users`, up to 100) gives the full, exact profile.
`get_music` reads a sound by its id (`MusicDetail`; its count of videos is rounded by TikTok), `get_music_videos`
the videos that use it. `get_user_playlists` gives the playlists of an account (`Playlist`),
`get_playlist_videos` the videos of one. `get_related_videos` (one page of up to 16) and `get_trending_videos`
(up to 50) have no cursor and no next page.
`search_music` is the sound search of TikTok (the "Sounds" tab; short sounds, `MusicSummary`), `search_live`
its live search (the "LIVE" tab; `LiveRoom`). `get_user_live` says whether an account is live now
(`LiveRoom`, with `live` false and no room fields when it is not; 1 credit either way).
`get_video_transcript` gives the transcript of a video from its subtitles (`Transcript`: timed segments and the
whole text); `lang` picks a language (`eng-US` or `eng`), and a video with no subtitles is a `not_found` with
reason `unavailable`, free. There are no stream addresses or video files.
`search_hashtags` gives the hashtags for a query, most used first (`HashtagSummary`). TikTok gives a logged-out
visitor no hashtag search, so it reads about 24 videos of the general search and ranks their hashtags by
`result_videos` (how many of those videos use the hashtag), then `result_plays` (the sum of their plays). These
counts are of those videos only, not the totals of TikTok: `get_hashtag` gives those. `count` is 1 to 30,
default 10, and there is no cursor and no next page.
There are none of the filters or the sorting of the Videos tab of search (TikTok ignores them for a logged-out
visitor), and no liked videos.

Docs: https://tikdataapi.com/docs. API reference: https://tikdataapi.com/reference.

## Regenerate

`../generate.sh` regenerates both SDKs. The Python half alone, with the same pinned generator:

```bash
cd sdk/python && uv tool run --from 'openapi-python-client==0.29.*' openapi-python-client generate \
  --path ../../openapi.yaml --config config.yaml --output-path tikdataapi --overwrite
../patch-python-metadata.sh
```
