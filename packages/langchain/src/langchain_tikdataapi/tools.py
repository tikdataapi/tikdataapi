"""LangChain tools over the tikdataapi.com read endpoints.

Every tool is read-only. The credit cost is written into each description, so a
model that plans a multi-step read knows what the plan costs before it runs it.

The tool names are the names of the tools of the hosted MCP server with a
``tiktok_`` prefix, so they stay unique next to the tools of other toolkits:
``tiktok_get_user_videos`` is the MCP tool ``get_user_videos``.
"""

from __future__ import annotations

import json
import re
from typing import Any, Sequence
from urllib.parse import quote

from langchain_core.callbacks import AsyncCallbackManagerForToolRun, CallbackManagerForToolRun
from langchain_core.tools import BaseTool
from pydantic import BaseModel, ConfigDict, Field

from .client import TikdataapiClient


#: A video or comment id: the digits at the end of the address of the video.
_NUMERIC_ID = re.compile(r"^\d{1,20}$")
#: The id of a sound or of a playlist: up to 25 digits.
_LONG_ID = re.compile(r"^\d{1,25}$")
#: A transcript language: a LanguageCodeName of TikTok ("eng-US") or its first part ("eng").
_LANG = re.compile(r"^[A-Za-z0-9-]{2,20}$")


def _user(value: str) -> str:
    """A username arrives with or without the @; a sec_uid has none to remove."""
    return str(value).strip().lstrip("@")


def _hashtag(value: str) -> str:
    return str(value).strip().lstrip("#")


def _seg(value: Any) -> str:
    """One URL path segment. The value comes from a model, so nothing in it may
    act as a path: a slash is sent percent-encoded, and a segment that is empty
    or only dots ("..") is refused, because encoding does not change a dot."""
    s = str(value).strip()
    if s.strip(".") == "":
        raise ValueError("a user, id or hashtag must not be empty or only dots")
    return quote(s, safe="")


def _numeric(value: Any, what: str, digits: int = 20) -> str:
    """A video, comment, sound or playlist id for a path. Digits only, also
    when the tool is called without its schema."""
    s = str(value).strip()
    if not (_LONG_ID if digits == 25 else _NUMERIC_ID).match(s):
        raise ValueError(f"{what} must be a numeric id, 1 to {digits} digits")
    return s


def _dump(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


class _Base(BaseTool):
    """Shared plumbing: one client, JSON in and JSON out."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    client: TikdataapiClient
    response_format: str = "content"

    def _call(self, **kwargs: Any) -> tuple[str, dict[str, Any] | None]:
        raise NotImplementedError

    def _run(self, run_manager: CallbackManagerForToolRun | None = None, **kwargs: Any) -> str:
        path, params = self._call(**kwargs)
        return _dump(self.client.get(path, params))

    async def _arun(self, run_manager: AsyncCallbackManagerForToolRun | None = None, **kwargs: Any) -> str:
        path, params = self._call(**kwargs)
        return _dump(await self.client.aget(path, params))


_FRESH = "Read TikTok again and skip the cache. Costs double for an item that has a cached copy."
_CURSOR = "next_cursor from the previous page."
_USER = (
    "Username, with or without the leading @ (for example tiktok), or the sec_uid of the account. "
    "The sec_uid stays the same when the username changes."
)


def _count(default: int, maximum: int) -> Any:
    # The API answers `default` items when count is left out. Both numbers
    # differ per endpoint, so say them here.
    return Field(
        default=None,
        ge=1,
        le=maximum,
        description=(
            f"Results on this page, 1 to {maximum}. Default {default}. A page can come back shorter; "
            "next_cursor then continues with no gap."
        ),
    )


# --- users ---------------------------------------------------------------


class _UserArgs(BaseModel):
    user: str = Field(description=_USER)
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetUser(_Base):
    name: str = "tiktok_get_user"
    description: str = (
        "Public profile of one TikTok account, by username or sec_uid: nickname, bio, counts of "
        "followers, following, likes and videos, verified and private state. Costs 1 credit."
    )
    args_schema: type[BaseModel] = _UserArgs

    def _call(self, user: str, fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/users/{_seg(_user(user))}", {"fresh": fresh}


class _UsersArgs(BaseModel):
    usernames: Sequence[str] = Field(min_length=1, max_length=100, description="Up to 100 usernames in one call.")
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetUsers(_Base):
    name: str = "tiktok_get_users"
    description: str = (
        "Profiles of up to 100 TikTok accounts in ONE call, by username. Prefer this over repeated "
        "single reads: it is one request and one rate-limit slot. Costs 1 credit per profile found; "
        "usernames that do not exist are listed in errors with a reason and cost nothing."
    )
    args_schema: type[BaseModel] = _UsersArgs

    def _call(self, usernames: Sequence[str], fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        clean = [_user(u) for u in usernames if _user(u)]
        if not clean:
            raise ValueError("give at least one username")
        if len(clean) > 100:
            raise ValueError("at most 100 usernames in one call")
        return "/v1/users/batch", {"usernames": ",".join(clean), "fresh": fresh}


class _UserVideosArgs(BaseModel):
    user: str = Field(description=_USER)
    count: int | None = _count(16, 50)
    cursor: str | None = Field(default=None, description=_CURSOR)
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetUserVideos(_Base):
    name: str = "tiktok_get_user_videos"
    description: str = (
        "Videos of one TikTok account: pinned videos first, then newest first, with their counts of "
        "plays, likes, comments and shares. Pages with next_cursor. Costs 0.25 credit per video; a private "
        "account gives an empty list and costs nothing."
    )
    args_schema: type[BaseModel] = _UserVideosArgs

    def _call(
        self, user: str, count: int | None = None, cursor: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/users/{_seg(_user(user))}/videos", {
            "count": self.client.cap(count),
            "cursor": cursor,
            "fresh": fresh,
        }


class _UsersVideosArgs(BaseModel):
    users: Sequence[str] = Field(
        min_length=1, max_length=20, description="Up to 20 usernames or sec_uids in one call."
    )
    count: int | None = Field(default=None, ge=1, le=16, description="Videos for each account, 1 to 16. Default 3.")
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetUsersVideos(_Base):
    name: str = "tiktok_get_users_videos"
    description: str = (
        "Newest videos of up to 20 TikTok accounts in ONE call: count videos for each account, pinned "
        "first, one entry per account. Prefer this over repeated tiktok_get_user_videos calls. Costs 1 "
        "credit per video; an account with no public videos, or a private one, is an empty list and "
        "costs nothing."
    )
    args_schema: type[BaseModel] = _UsersVideosArgs

    def _call(
        self, users: Sequence[str], count: int | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        clean = [_user(u) for u in users if _user(u)]
        if not clean:
            raise ValueError("give at least one username or sec_uid")
        if len(clean) > 20:
            raise ValueError("at most 20 users in one call")
        if count is not None and not 1 <= count <= 16:
            raise ValueError("count must be from 1 to 16")
        # max_results caps the videos for each account, as it caps a page elsewhere.
        per_user = self.client.cap(count if count is not None else 3)
        return "/v1/users/videos/batch", {"users": ",".join(clean), "count": per_user, "fresh": fresh}


class _UserListArgs(BaseModel):
    user: str = Field(description=_USER)
    count: int | None = _count(30, 50)
    cursor: str | None = Field(default=None, description=_CURSOR)
    fresh: bool | None = Field(default=None, description=_FRESH)


def _user_list(what: str) -> str:
    return (
        f"{what} newest first, as TikTok gives them. Each entry is a profile with its counts; the "
        "counts may be rounded, tiktok_get_user gives the exact ones. Pages with next_cursor. Costs 1 "
        "credit per account; an empty list costs nothing."
    )


class _UserList(_Base):
    #: The last segment of the route: followers or following.
    list_name: str = ""

    def _call(
        self, user: str, count: int | None = None, cursor: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/users/{_seg(_user(user))}/{self.list_name}", {
            "count": self.client.cap(count),
            "cursor": cursor,
            "fresh": fresh,
        }


class GetUserFollowers(_UserList):
    name: str = "tiktok_get_user_followers"
    description: str = _user_list("Accounts that follow one TikTok account, by username or sec_uid:")
    args_schema: type[BaseModel] = _UserListArgs
    list_name: str = "followers"


class GetUserFollowing(_UserList):
    name: str = "tiktok_get_user_following"
    description: str = _user_list("Accounts that one TikTok account follows, by username or sec_uid:")
    args_schema: type[BaseModel] = _UserListArgs
    list_name: str = "following"


class GetUserReposts(_UserList):
    name: str = "tiktok_get_user_reposts"
    description: str = (
        "Videos that one TikTok account reposted, by username or sec_uid, in the order of TikTok. Pages "
        "with next_cursor. Costs 0.25 credit per video; a private account or an account with no repost "
        "gives an empty list and costs nothing."
    )
    args_schema: type[BaseModel] = _UserVideosArgs
    list_name: str = "reposts"


class _UserPlaylistsArgs(BaseModel):
    user: str = Field(description=_USER)
    count: int | None = _count(20, 50)
    cursor: str | None = Field(default=None, description=_CURSOR)
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetUserPlaylists(_UserList):
    name: str = "tiktok_get_user_playlists"
    description: str = (
        "Playlists that one TikTok account made, by username or sec_uid: id, name, number of videos, "
        "cover and author of each. Read the videos of one with tiktok_get_playlist_videos. Pages with "
        "next_cursor. Costs 0.25 credit per playlist; an account with no playlist gives an empty list and "
        "costs nothing."
    )
    args_schema: type[BaseModel] = _UserPlaylistsArgs
    list_name: str = "playlists"


class GetUserLive(_Base):
    name: str = "tiktok_get_user_live"
    description: str = (
        "Whether one TikTok account, by username or sec_uid, is live now. When it is: the room id, "
        "title, viewers now, start time and cover. When it is not: live false and no room fields. No "
        "stream addresses. Costs 1 credit either way."
    )
    args_schema: type[BaseModel] = _UserArgs

    def _call(self, user: str, fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/users/{_seg(_user(user))}/live", {"fresh": fresh}


# --- videos --------------------------------------------------------------


class _VideoArgs(BaseModel):
    id: str = Field(
        pattern=r"^\d{1,20}$",
        description="Numeric video id, as a string: the number at the end of the address of the video.",
    )
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetVideo(_Base):
    name: str = "tiktok_get_video"
    description: str = (
        "One TikTok video by id: caption, author, sound, hashtags, counts of plays, likes, comments, "
        "shares and saves. Costs 1 credit."
    )
    args_schema: type[BaseModel] = _VideoArgs

    def _call(self, id: str, fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/videos/{_numeric(id, 'id')}", {"fresh": fresh}


class _VideosArgs(BaseModel):
    ids: Sequence[str] = Field(min_length=1, max_length=100, description="Up to 100 numeric video ids in one call.")
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetVideos(_Base):
    name: str = "tiktok_get_videos"
    description: str = (
        "Up to 100 TikTok videos by id in ONE call. Prefer this over repeated single reads. Costs 1 "
        "credit per video found; deleted, private or removed videos are listed in errors with a reason "
        "and cost nothing."
    )
    args_schema: type[BaseModel] = _VideosArgs

    def _call(self, ids: Sequence[str], fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        clean = [_numeric(i, "each id") for i in ids]
        if not clean:
            raise ValueError("give at least one video id")
        if len(clean) > 100:
            raise ValueError("at most 100 ids in one call")
        return "/v1/videos/batch", {"ids": ",".join(clean), "fresh": fresh}


class _RelatedArgs(BaseModel):
    video_id: str = Field(pattern=r"^\d{1,20}$", description="Numeric id of the video, as a string.")
    count: int | None = Field(
        default=None, ge=1, le=16, description="Videos to return, 1 to 16. Default 16. There is no next page."
    )
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetRelatedVideos(_Base):
    name: str = "tiktok_get_related_videos"
    description: str = (
        'Videos that TikTok shows next to one video ("You may like"), in the order of TikTok. One page '
        "of at most 16 videos, with no next page. Costs 0.25 credit per video."
    )
    args_schema: type[BaseModel] = _RelatedArgs

    def _call(
        self, video_id: str, count: int | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/videos/{_numeric(video_id, 'video_id')}/related", {
            "count": self.client.cap(count),
            "fresh": fresh,
        }


class _TrendingArgs(BaseModel):
    count: int | None = Field(
        default=None, ge=1, le=50, description="Videos to return, 1 to 50. Default 16. There is no next page."
    )
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetTrendingVideos(_Base):
    name: str = "tiktok_get_trending_videos"
    description: str = (
        "Videos of the explore feed that TikTok shows a logged-out visitor, as TikTok gives them, with "
        "no repeats in one answer. No cursor: a call after the cache window (2 minutes) gives a new "
        "set. Costs 0.25 credit per video."
    )
    args_schema: type[BaseModel] = _TrendingArgs

    def _call(self, count: int | None = None, fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        return "/v1/trending/videos", {"count": self.client.cap(count), "fresh": fresh}


class _TranscriptArgs(BaseModel):
    video_id: str = Field(pattern=r"^\d{1,20}$", description="Numeric id of the video, as a string.")
    lang: str | None = Field(
        default=None,
        pattern=r"^[A-Za-z0-9-]{2,20}$",
        description=(
            "Language of the transcript, as TikTok names it (eng-US) or its first part (eng). Default: the "
            "first speech-recognition transcript, else the first one. The languages of a video are in the "
            "field languages."
        ),
    )
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetVideoTranscript(_Base):
    name: str = "tiktok_get_video_transcript"
    description: str = (
        "The transcript of one TikTok video, from the subtitles of TikTok (most are made by its speech "
        "recognition, source ASR): timed segments (start and end in seconds, text), the whole text, the "
        "language, and the languages the video has. Costs 1 credit; a video with no subtitles gives a "
        "not_found with reason unavailable and costs nothing."
    )
    args_schema: type[BaseModel] = _TranscriptArgs

    def _call(
        self, video_id: str, lang: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        if lang is not None and not _LANG.match(str(lang)):
            raise ValueError("lang must be 2 to 20 letters, digits or -, as eng-US or eng")
        return f"/v1/videos/{_numeric(video_id, 'video_id')}/transcript", {"lang": lang, "fresh": fresh}


class _CommentsArgs(BaseModel):
    video_id: str = Field(pattern=r"^\d{1,20}$", description="Numeric id of the video, as a string.")
    count: int | None = _count(20, 50)
    cursor: str | None = Field(default=None, description=_CURSOR)
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetComments(_Base):
    name: str = "tiktok_get_comments"
    description: str = (
        "Comments of one TikTok video, in the order of TikTok: pinned first, then the most relevant. "
        "Only the comments of the video; read the replies to one comment with "
        "tiktok_get_comment_replies. Pages with next_cursor. Costs 0.25 credit per comment; a video with "
        "comments turned off gives an empty list and costs nothing."
    )
    args_schema: type[BaseModel] = _CommentsArgs

    def _call(
        self, video_id: str, count: int | None = None, cursor: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/videos/{_numeric(video_id, 'video_id')}/comments", {
            "count": self.client.cap(count),
            "cursor": cursor,
            "fresh": fresh,
        }


class _VideosCommentsArgs(BaseModel):
    ids: Sequence[str] = Field(min_length=1, max_length=20, description="1 to 20 numeric video ids, as strings.")
    count: int | None = Field(
        default=None,
        ge=1,
        le=50,
        description=(
            "Comments for each video, 1 to 50. Default 20. An entry can come back shorter; its "
            "next_cursor then continues with no gap."
        ),
    )
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetVideosComments(_Base):
    name: str = "tiktok_get_videos_comments"
    description: str = (
        "Comments of up to 20 TikTok videos in ONE call, by video id: count comments for each video, in "
        "the order of TikTok (pinned first, then the most relevant). One entry per video, in input order. "
        "Prefer this over repeated tiktok_get_comments calls. Costs 0.25 credit per comment; a video with no "
        "comments, or with comments turned off, is an empty list and costs nothing; a video that could "
        "not be read is listed in errors and costs nothing. To read more of one video, pass the "
        "next_cursor of its entry as cursor to tiktok_get_comments."
    )
    args_schema: type[BaseModel] = _VideosCommentsArgs

    def _call(
        self, ids: Sequence[str], count: int | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        clean = [_numeric(i, "each id") for i in ids]
        if not clean:
            raise ValueError("give at least one video id")
        if len(clean) > 20:
            raise ValueError("at most 20 ids in one call")
        if count is not None and not 1 <= count <= 50:
            raise ValueError("count must be from 1 to 50")
        # max_results caps the comments for each video, as it caps a page elsewhere.
        per_video = self.client.cap(count if count is not None else 20)
        return "/v1/videos/comments/batch", {"ids": ",".join(clean), "count": per_video, "fresh": fresh}


class _RepliesArgs(BaseModel):
    video_id: str = Field(pattern=r"^\d{1,20}$", description="Numeric id of the video, as a string.")
    comment_id: str = Field(
        pattern=r"^\d{1,20}$", description="Numeric id of the comment, from tiktok_get_comments."
    )
    count: int | None = _count(20, 50)
    cursor: str | None = Field(default=None, description=_CURSOR)
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetCommentReplies(_Base):
    name: str = "tiktok_get_comment_replies"
    description: str = (
        "Replies to one comment of a TikTok video, oldest first, as TikTok shows them under the "
        "comment. The replies field of a comment says how many there are. Pages with next_cursor. "
        "Costs 0.25 credit per reply."
    )
    args_schema: type[BaseModel] = _RepliesArgs

    def _call(
        self,
        video_id: str,
        comment_id: str,
        count: int | None = None,
        cursor: str | None = None,
        fresh: bool | None = None,
    ) -> tuple[str, dict[str, Any] | None]:
        video = _numeric(video_id, "video_id")
        comment = _numeric(comment_id, "comment_id")
        return f"/v1/videos/{video}/comments/{comment}/replies", {
            "count": self.client.cap(count),
            "cursor": cursor,
            "fresh": fresh,
        }


# --- hashtags ------------------------------------------------------------


class _HashtagArgs(BaseModel):
    name: str = Field(description="The hashtag, with or without the leading #, in any case. Example: fyp")
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetHashtag(_Base):
    name: str = "tiktok_get_hashtag"
    description: str = (
        "One TikTok hashtag: its id, description, and the counts of its videos and of their views. "
        "Costs 1 credit."
    )
    args_schema: type[BaseModel] = _HashtagArgs

    def _call(self, name: str, fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/hashtags/{_seg(_hashtag(name))}", {"fresh": fresh}


class _HashtagVideosArgs(BaseModel):
    name: str = Field(description="The hashtag, with or without the leading #, in any case. Example: fyp")
    count: int | None = _count(30, 50)
    cursor: str | None = Field(default=None, description=_CURSOR)
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetHashtagVideos(_Base):
    name: str = "tiktok_get_hashtag_videos"
    description: str = (
        "Videos of one TikTok hashtag, in the order of the hashtag page of TikTok: popular videos, not "
        "newest first. Pages with next_cursor. Costs 0.25 credit per video."
    )
    args_schema: type[BaseModel] = _HashtagVideosArgs

    def _call(
        self, name: str, count: int | None = None, cursor: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/hashtags/{_seg(_hashtag(name))}/videos", {
            "count": self.client.cap(count),
            "cursor": cursor,
            "fresh": fresh,
        }


# --- sounds and playlists ------------------------------------------------

_MUSIC_ID = (
    "Numeric id of the sound, as a string: the number at the end of its address "
    "(tiktok.com/music/<name>-<id>), or music.id of a video. Example: 6696419263248336898"
)


class _MusicArgs(BaseModel):
    music_id: str = Field(pattern=r"^\d{1,25}$", description=_MUSIC_ID)
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetMusic(_Base):
    name: str = "tiktok_get_music"
    description: str = (
        "One TikTok sound (music) by id: title, author, album, duration, whether it is an original "
        "sound, the account of the artist or of its maker, and the number of videos that use it "
        "(rounded by TikTok). Costs 1 credit."
    )
    args_schema: type[BaseModel] = _MusicArgs

    def _call(self, music_id: str, fresh: bool | None = None) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/music/{_numeric(music_id, 'music_id', 25)}", {"fresh": fresh}


class _MusicVideosArgs(BaseModel):
    music_id: str = Field(pattern=r"^\d{1,25}$", description=_MUSIC_ID)
    count: int | None = _count(30, 50)
    cursor: str | None = Field(default=None, description=_CURSOR)
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetMusicVideos(_Base):
    name: str = "tiktok_get_music_videos"
    description: str = (
        "Videos that use one TikTok sound, in the order of the sound page of TikTok: popular videos, "
        "not newest first. Pages with next_cursor. Costs 0.25 credit per video."
    )
    args_schema: type[BaseModel] = _MusicVideosArgs

    def _call(
        self, music_id: str, count: int | None = None, cursor: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/music/{_numeric(music_id, 'music_id', 25)}/videos", {
            "count": self.client.cap(count),
            "cursor": cursor,
            "fresh": fresh,
        }


class _PlaylistVideosArgs(BaseModel):
    playlist_id: str = Field(
        pattern=r"^\d{1,25}$",
        description=(
            "Numeric id of the playlist, as a string: the id of an entry of tiktok_get_user_playlists, "
            "or the number at the end of the address of the playlist."
        ),
    )
    count: int | None = _count(30, 50)
    cursor: str | None = Field(default=None, description=_CURSOR)
    fresh: bool | None = Field(default=None, description=_FRESH)


class GetPlaylistVideos(_Base):
    name: str = "tiktok_get_playlist_videos"
    description: str = (
        "Videos of one TikTok playlist, in the order of the playlist. Pages with next_cursor. Costs 1 "
        "credit per video; an empty playlist costs nothing."
    )
    args_schema: type[BaseModel] = _PlaylistVideosArgs

    def _call(
        self, playlist_id: str, count: int | None = None, cursor: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        return f"/v1/playlists/{_numeric(playlist_id, 'playlist_id', 25)}/videos", {
            "count": self.client.cap(count),
            "cursor": cursor,
            "fresh": fresh,
        }


# --- search --------------------------------------------------------------


def _search_args(example: str, default: int) -> type[BaseModel]:
    class _SearchArgs(BaseModel):
        query: str = Field(
            min_length=1,
            max_length=200,
            description=(
                "Words to search for, as typed in the search box of TikTok: 1 to 100 characters after runs "
                f"of spaces are made one. Example: {example}"
            ),
        )
        count: int | None = _count(default, 50)
        cursor: str | None = Field(default=None, description=_CURSOR)
        fresh: bool | None = Field(default=None, description=_FRESH)

    return _SearchArgs


class _Search(_Base):
    #: The last segment of the route: videos or users.
    kind: str = ""

    def _call(
        self, query: str, count: int | None = None, cursor: str | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        q = " ".join(str(query).split())
        if not q:
            raise ValueError("query must not be empty")
        return f"/v1/search/{self.kind}", {
            "query": q,
            "count": self.client.cap(count),
            "cursor": cursor,
            "fresh": fresh,
        }


class SearchVideos(_Search):
    name: str = "tiktok_search_videos"
    description: str = (
        'Videos that the general search of TikTok (the "Top" tab) finds for a query, in the order of '
        "TikTok. Videos only: for accounts use tiktok_search_users, for sounds tiktok_search_music, for "
        "live rooms tiktok_search_live, for hashtags tiktok_search_hashtags. No filters or sorting. Pages "
        "with next_cursor. Costs 0.25 credit per video; a query with no result gives an empty list and costs "
        "nothing."
    )
    args_schema: type[BaseModel] = _search_args("street food", 12)
    kind: str = "videos"


class SearchUsers(_Search):
    name: str = "tiktok_search_users"
    description: str = (
        'Accounts that the account search of TikTok (the "Users" tab) finds for a query, in the order '
        "of TikTok. Each entry is a short profile: id, username, sec_uid, nickname, bio, avatar, "
        "verified, followers (rounded by TikTok) and likes. For the full, exact profile use "
        "tiktok_get_user or tiktok_get_users. Pages with next_cursor. Costs 0.25 credit per account; a "
        "query with no result gives an empty list and costs nothing."
    )
    args_schema: type[BaseModel] = _search_args("cooking", 10)
    kind: str = "users"


class SearchMusic(_Search):
    name: str = "tiktok_search_music"
    description: str = (
        'Sounds (music) that the sound search of TikTok (the "Sounds" tab) finds for a query, in the '
        "order of TikTok. Each entry is a short sound: id, title, author, album, duration, cover, whether "
        "it is an original sound, and the number of videos that use it when TikTok gives it. For the full "
        "sound use tiktok_get_music, for its videos tiktok_get_music_videos. Pages with next_cursor. Costs "
        "0.25 credit per sound; a query with no result gives an empty list and costs nothing."
    )
    args_schema: type[BaseModel] = _search_args("lofi", 12)
    kind: str = "music"


class SearchLive(_Search):
    name: str = "tiktok_search_live"
    description: str = (
        'Live rooms that the live search of TikTok (the "LIVE" tab) finds for a query, in the order of '
        "TikTok: room id, title, viewers now, start time, cover and the account that hosts it. No stream "
        "addresses. Results change fast; the cache window is 1 minute. Costs 0.25 credit per room; a query "
        "with no result gives an empty list and costs nothing."
    )
    args_schema: type[BaseModel] = _search_args("cooking", 12)
    kind: str = "live"


class _HashtagSearchArgs(BaseModel):
    query: str = Field(
        min_length=1,
        max_length=200,
        description=(
            "Words to search for, as typed in the search box of TikTok: 1 to 100 characters after runs "
            "of spaces are made one. Example: street food"
        ),
    )
    count: int | None = Field(
        default=None, ge=1, le=30, description="Hashtags to return, 1 to 30. Default 10. There is no next page."
    )
    fresh: bool | None = Field(default=None, description=_FRESH)


class SearchHashtags(_Base):
    name: str = "tiktok_search_hashtags"
    description: str = (
        "Hashtags for a query, most used first. TikTok gives no hashtag search to a logged-out visitor, so "
        "this reads about 24 videos of the general search (tiktok_search_videos) and ranks the hashtags of "
        "those videos: result_videos is how many of them use the hashtag, result_plays the sum of their "
        "plays. These are not the totals of TikTok: for the total views and videos of a hashtag use "
        "tiktok_get_hashtag. No next page. Costs 0.25 credit per hashtag; a query with no result gives an "
        "empty list and costs nothing."
    )
    args_schema: type[BaseModel] = _HashtagSearchArgs

    def _call(
        self, query: str, count: int | None = None, fresh: bool | None = None
    ) -> tuple[str, dict[str, Any] | None]:
        q = " ".join(str(query).split())
        if not q:
            raise ValueError("query must not be empty")
        return "/v1/search/hashtags", {"query": q, "count": self.client.cap(count), "fresh": fresh}


# --- account -------------------------------------------------------------


class _NoArgs(BaseModel):
    pass


class GetBalance(_Base):
    name: str = "tiktok_get_balance"
    description: str = (
        "Credits left on this key and its rate limit. Free. Call it before a large read to check "
        "the budget covers the plan."
    )
    args_schema: type[BaseModel] = _NoArgs

    def _call(self) -> tuple[str, dict[str, Any] | None]:
        return "/v1/me", None


ALL_TOOLS: tuple[type[_Base], ...] = (
    GetUser,
    GetUsers,
    GetUserVideos,
    GetUsersVideos,
    GetUserFollowers,
    GetUserFollowing,
    GetUserReposts,
    GetUserPlaylists,
    GetUserLive,
    GetVideo,
    GetVideos,
    GetRelatedVideos,
    GetTrendingVideos,
    GetVideoTranscript,
    GetComments,
    GetVideosComments,
    GetCommentReplies,
    GetHashtag,
    GetHashtagVideos,
    GetMusic,
    GetMusicVideos,
    GetPlaylistVideos,
    SearchVideos,
    SearchUsers,
    SearchMusic,
    SearchLive,
    SearchHashtags,
    GetBalance,
)
