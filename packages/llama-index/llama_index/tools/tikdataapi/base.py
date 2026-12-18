"""LlamaIndex tool spec for tikdataapi.com: read-only public TikTok data.

Every method is a tool. The docstring is what the model reads, so each one says
what the call costs in credits. The method names are the names of the tools of
the hosted MCP server.
"""

from __future__ import annotations

import functools
import re
from typing import Any, Callable, List, Optional
from urllib.parse import quote

from llama_index.core.tools.tool_spec.base import BaseToolSpec

from .client import TikdataapiAuthError, TikdataapiClient, TikdataapiError

__all__ = ["TikdataapiToolSpec", "TikdataapiClient", "TikdataapiError", "TikdataapiAuthError"]


def _bad_request(message: str) -> dict:
    """An argument error in the shape of an API error, so the model can repair the call."""
    return {"error": {"code": "bad_request", "message": message}}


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


class _BadArgument(ValueError):
    """An argument no request can be built from."""


def _seg(value: Any) -> str:
    """One URL path segment. The value comes from a model, so nothing in it may
    act as a path: a slash is sent percent-encoded, and a segment that is empty
    or only dots ("..") is refused, because encoding does not change a dot."""
    s = str(value).strip()
    if s.strip(".") == "":
        raise _BadArgument("a user, id or hashtag must not be empty or only dots")
    return quote(s, safe="")


def _numeric(value: Any, what: str, digits: int = 20) -> str:
    """A video, comment, sound or playlist id: digits only."""
    s = str(value).strip()
    if not (_LONG_ID if digits == 25 else _NUMERIC_ID).match(s):
        raise _BadArgument(f"{what} must be a numeric id, 1 to {digits} digits")
    return s


def _repairable(fn: Callable[..., dict]) -> Callable[..., dict]:
    """Give a bad argument back as data, like an API error, so the model can repair the call."""

    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> dict:
        try:
            return fn(*args, **kwargs)
        except _BadArgument as err:
            return _bad_request(str(err))

    return wrapper


class TikdataapiToolSpec(BaseToolSpec):
    """Read public TikTok data: profiles, the videos of an account, its reposts, playlists, followers and
    following, whether it is live, videos, transcripts, related and trending videos, comments, replies, hashtags,
    sounds and their videos, the videos of a playlist, and video, account, sound, live and hashtag search.

    Read-only. No posting, no likes, no direct messages, no private data, no
    TikTok login: what a logged-out visitor of tiktok.com sees. That includes
    the general ("Top") search of TikTok, videos only, its account search (the
    "Users" tab), its sound and live search (the "Sounds" and "LIVE" tabs),
    and the follower and following lists of an account. TikTok gives a
    logged-out visitor no hashtag search, so hashtag search ranks the hashtags
    of the videos of the general search. It does not include the filters and
    sorting of the Videos tab of search, liked videos, video files, or the
    streams of live rooms.

    Args:
        api_key: Key from https://tikdataapi.com/dashboard. Read from
            ``TIKDATAAPI_KEY`` when not given.
        max_results: Ceiling on the page size of every paging tool, so one agent
            step cannot spend more than you allow.
    """

    spec_functions = [
        "get_user",
        "get_users",
        "get_user_videos",
        "get_users_videos",
        "get_user_followers",
        "get_user_following",
        "get_user_reposts",
        "get_user_playlists",
        "get_user_live",
        "get_video",
        "get_videos",
        "get_related_videos",
        "get_trending_videos",
        "get_video_transcript",
        "get_comments",
        "get_videos_comments",
        "get_comment_replies",
        "get_hashtag",
        "get_hashtag_videos",
        "get_music",
        "get_music_videos",
        "get_playlist_videos",
        "search_videos",
        "search_users",
        "search_music",
        "search_live",
        "search_hashtags",
        "get_balance",
    ]

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        max_results: Optional[int] = None,
        **client_kwargs: Any,
    ) -> None:
        self.client = TikdataapiClient(api_key, max_results=max_results, **client_kwargs)

    # --- users -----------------------------------------------------------

    @_repairable
    def get_user(self, user: str) -> dict:
        """Read the public profile of one TikTok account. Costs 1 credit.

        Gives the nickname, bio, the counts of followers, following, likes and
        videos, and whether the account is verified or private.

        Args:
            user: Username, with or without the leading @ (for example tiktok),
                or the sec_uid of the account. The sec_uid stays the same when the
                username changes.
        """
        return self.client.get(f"/v1/users/{_seg(_user(user))}")

    def get_users(self, usernames: List[str]) -> dict:
        """Read up to 100 TikTok profiles in ONE call, by username.

        Prefer this over repeated single reads: one request, one rate-limit slot.
        Costs 1 credit per profile found; usernames that do not exist are listed
        in ``errors`` with a reason and cost nothing.

        Args:
            usernames: Usernames, at most 100.
        """
        clean = [_user(u) for u in usernames if _user(u)]
        if not clean:
            return _bad_request("give at least one username")
        if len(clean) > 100:
            return _bad_request("at most 100 usernames in one call")
        return self.client.get("/v1/users/batch", {"usernames": ",".join(clean)})

    @_repairable
    def get_user_videos(self, user: str, count: Optional[int] = None, cursor: Optional[str] = None) -> dict:
        """Read the videos of one TikTok account: pinned first, then newest first.

        Each video has its counts of plays, likes, comments and shares. Costs 1
        credit per video; a private account gives an empty list and costs nothing.

        Args:
            user: Username (with or without @) or sec_uid.
            count: Videos on this page, 1 to 50. Default 16. A page can come back
                shorter; next_cursor then continues with no gap.
            cursor: next_cursor from the previous page.
        """
        if count is not None and not 1 <= count <= 50:
            return _bad_request("count must be from 1 to 50")
        return self.client.get(
            f"/v1/users/{_seg(_user(user))}/videos", {"count": self.client.cap(count), "cursor": cursor}
        )

    def get_users_videos(self, users: List[str], count: Optional[int] = None) -> dict:
        """Read the newest videos of up to 20 TikTok accounts in ONE call.

        One entry per account, pinned videos first. Prefer this over repeated
        get_user_videos calls. Costs 0.25 credit per video; an account with no
        public videos, or a private one, is an empty list and costs nothing.

        Args:
            users: Usernames or sec_uids, at most 20.
            count: Videos for each account, 1 to 16. Default 3.
        """
        clean = [_user(u) for u in users if _user(u)]
        if not clean:
            return _bad_request("give at least one username or sec_uid")
        if len(clean) > 20:
            return _bad_request("at most 20 users in one call")
        if count is not None and not 1 <= count <= 16:
            return _bad_request("count must be from 1 to 16")
        # max_results caps the videos for each account, as it caps a page elsewhere.
        per_user = self.client.cap(count if count is not None else 3)
        return self.client.get("/v1/users/videos/batch", {"users": ",".join(clean), "count": per_user})

    @_repairable
    def get_user_reposts(self, user: str, count: Optional[int] = None, cursor: Optional[str] = None) -> dict:
        """Read the videos that one TikTok account reposted, in the order of TikTok.

        Costs 0.25 credit per video; a private account or an account with no repost
        gives an empty list and costs nothing.

        Args:
            user: Username (with or without @) or sec_uid.
            count: Videos on this page, 1 to 50. Default 16. A page can come back
                shorter; next_cursor then continues with no gap.
            cursor: next_cursor from the previous page.
        """
        return self._user_list(user, "reposts", count, cursor)

    @_repairable
    def get_user_playlists(self, user: str, count: Optional[int] = None, cursor: Optional[str] = None) -> dict:
        """Read the playlists that one TikTok account made: id, name, number of videos, cover and author.

        Read the videos of one with get_playlist_videos. Costs 0.25 credit per
        playlist; an account with no playlist gives an empty list and costs
        nothing.

        Args:
            user: Username (with or without @) or sec_uid.
            count: Playlists on this page, 1 to 50. Default 20.
            cursor: next_cursor from the previous page.
        """
        return self._user_list(user, "playlists", count, cursor)

    @_repairable
    def get_user_live(self, user: str) -> dict:
        """Read whether one TikTok account is live now. Costs 1 credit, live or not.

        When it is live: the room id, title, viewers now, start time and cover.
        When it is not: live false and no room fields. No stream addresses.

        Args:
            user: Username (with or without @) or sec_uid.
        """
        return self.client.get(f"/v1/users/{_seg(_user(user))}/live")

    def _user_list(self, user: str, which: str, count: Optional[int], cursor: Optional[str]) -> dict:
        if count is not None and not 1 <= count <= 50:
            return _bad_request("count must be from 1 to 50")
        return self.client.get(
            f"/v1/users/{_seg(_user(user))}/{which}", {"count": self.client.cap(count), "cursor": cursor}
        )

    @_repairable
    def get_user_followers(self, user: str, count: Optional[int] = None, cursor: Optional[str] = None) -> dict:
        """Read the accounts that follow one TikTok account, newest first, as TikTok gives them.

        Each entry is a profile with its counts; the counts may be rounded,
        get_user gives the exact ones. Costs 0.25 credit per account; an empty list
        costs nothing.

        Args:
            user: Username (with or without @) or sec_uid.
            count: Accounts on this page, 1 to 50. Default 30. A page can come back
                shorter; next_cursor then continues with no gap.
            cursor: next_cursor from the previous page.
        """
        return self._user_list(user, "followers", count, cursor)

    @_repairable
    def get_user_following(self, user: str, count: Optional[int] = None, cursor: Optional[str] = None) -> dict:
        """Read the accounts that one TikTok account follows, newest first, as TikTok gives them.

        Each entry is a profile with its counts; the counts may be rounded,
        get_user gives the exact ones. Costs 0.25 credit per account; an empty list
        costs nothing.

        Args:
            user: Username (with or without @) or sec_uid.
            count: Accounts on this page, 1 to 50. Default 30. A page can come back
                shorter; next_cursor then continues with no gap.
            cursor: next_cursor from the previous page.
        """
        return self._user_list(user, "following", count, cursor)

    # --- videos ----------------------------------------------------------

    @_repairable
    def get_video(self, id: str) -> dict:
        """Read one TikTok video by id. Costs 1 credit.

        Gives the caption, author, sound, hashtags, and the counts of plays,
        likes, comments, shares and saves.

        Args:
            id: Numeric video id, as a string: the number at the end of the
                address of the video.
        """
        return self.client.get(f"/v1/videos/{_numeric(id, 'id')}")

    @_repairable
    def get_videos(self, ids: List[str]) -> dict:
        """Read up to 100 TikTok videos by id in ONE call.

        Prefer this over repeated single reads: one request, one rate-limit slot.
        Costs 1 credit per video found; deleted, private or removed videos are
        listed in ``errors`` with a reason and cost nothing.

        Args:
            ids: Numeric video ids, at most 100.
        """
        clean = [_numeric(i, "each id") for i in ids]
        if not clean:
            return _bad_request("give at least one video id")
        if len(clean) > 100:
            return _bad_request("at most 100 ids in one call")
        return self.client.get("/v1/videos/batch", {"ids": ",".join(clean)})

    @_repairable
    def get_related_videos(self, video_id: str, count: Optional[int] = None) -> dict:
        """Read the videos that TikTok shows next to one video ("You may like"), in its order.

        One page of at most 16 videos, with no next page. Costs 0.25 credit per video.

        Args:
            video_id: Numeric id of the video, as a string.
            count: Videos to return, 1 to 16. Default 16.
        """
        if count is not None and not 1 <= count <= 16:
            return _bad_request("count must be from 1 to 16")
        return self.client.get(
            f"/v1/videos/{_numeric(video_id, 'video_id')}/related", {"count": self.client.cap(count)}
        )

    def get_trending_videos(self, count: Optional[int] = None) -> dict:
        """Read the videos of the explore feed that TikTok shows a logged-out visitor.

        No repeats in one answer. No cursor and no next page: a call after the
        cache window (2 minutes) gives a new set. Costs 0.25 credit per video.

        Args:
            count: Videos to return, 1 to 50. Default 16.
        """
        if count is not None and not 1 <= count <= 50:
            return _bad_request("count must be from 1 to 50")
        return self.client.get("/v1/trending/videos", {"count": self.client.cap(count)})

    @_repairable
    def get_video_transcript(self, video_id: str, lang: Optional[str] = None) -> dict:
        """Read the transcript of one TikTok video, from its subtitles. Costs 1 credit.

        Most subtitles are made by the speech recognition of TikTok (source ASR).
        Gives timed segments (start and end in seconds, text), the whole text,
        the language, and the languages the video has. A video with no subtitles
        gives a not_found with reason unavailable and costs nothing.

        Args:
            video_id: Numeric id of the video, as a string.
            lang: Language of the transcript, as TikTok names it (eng-US) or its
                first part (eng). Default: the first speech-recognition
                transcript, else the first one.
        """
        if lang is not None and not _LANG.match(str(lang)):
            return _bad_request("lang must be 2 to 20 letters, digits or -, as eng-US or eng")
        return self.client.get(f"/v1/videos/{_numeric(video_id, 'video_id')}/transcript", {"lang": lang})

    @_repairable
    def get_comments(self, video_id: str, count: Optional[int] = None, cursor: Optional[str] = None) -> dict:
        """Read the comments of one TikTok video: pinned first, then the most relevant.

        Only the comments of the video; read the replies to one comment with
        get_comment_replies. Costs 0.25 credit per comment; a video with comments
        turned off gives an empty list and costs nothing.

        Args:
            video_id: Numeric id of the video, as a string.
            count: Comments on this page, 1 to 50. Default 20.
            cursor: next_cursor from the previous page.
        """
        if count is not None and not 1 <= count <= 50:
            return _bad_request("count must be from 1 to 50")
        return self.client.get(
            f"/v1/videos/{_numeric(video_id, 'video_id')}/comments",
            {"count": self.client.cap(count), "cursor": cursor},
        )

    @_repairable
    def get_videos_comments(self, ids: List[str], count: Optional[int] = None) -> dict:
        """Read the comments of up to 20 TikTok videos in ONE call, by video id.

        count comments for each video, in the order of TikTok: pinned first,
        then the most relevant. One entry per video, in input order. Prefer this
        over repeated get_comments calls. Costs 0.25 credit per comment; a video
        with no comments, or with comments turned off, is an empty list and
        costs nothing; a video that could not be read is listed in ``errors``
        and costs nothing. To read more of one video, pass the next_cursor of
        its entry as cursor to get_comments.

        Args:
            ids: Numeric video ids, as strings, at most 20.
            count: Comments for each video, 1 to 50. Default 20. An entry can
                come back shorter; its next_cursor then continues with no gap.
        """
        clean = [_numeric(i, "each id") for i in ids]
        if not clean:
            return _bad_request("give at least one video id")
        if len(clean) > 20:
            return _bad_request("at most 20 ids in one call")
        if count is not None and not 1 <= count <= 50:
            return _bad_request("count must be from 1 to 50")
        # max_results caps the comments for each video, as it caps a page elsewhere.
        per_video = self.client.cap(count if count is not None else 20)
        return self.client.get("/v1/videos/comments/batch", {"ids": ",".join(clean), "count": per_video})

    @_repairable
    def get_comment_replies(
        self, video_id: str, comment_id: str, count: Optional[int] = None, cursor: Optional[str] = None
    ) -> dict:
        """Read the replies to one comment of a TikTok video, oldest first. Costs 0.25 credit per reply.

        The ``replies`` field of a comment says how many there are.

        Args:
            video_id: Numeric id of the video, as a string.
            comment_id: Numeric id of the comment, from get_comments.
            count: Replies on this page, 1 to 50. Default 20.
            cursor: next_cursor from the previous page.
        """
        if count is not None and not 1 <= count <= 50:
            return _bad_request("count must be from 1 to 50")
        video = _numeric(video_id, "video_id")
        comment = _numeric(comment_id, "comment_id")
        return self.client.get(
            f"/v1/videos/{video}/comments/{comment}/replies",
            {"count": self.client.cap(count), "cursor": cursor},
        )

    # --- hashtags --------------------------------------------------------

    @_repairable
    def get_hashtag(self, name: str) -> dict:
        """Read one TikTok hashtag: its id, and the counts of its videos and views. Costs 1 credit.

        Args:
            name: The hashtag, with or without the leading #, in any case. Example: fyp
        """
        return self.client.get(f"/v1/hashtags/{_seg(_hashtag(name))}")

    @_repairable
    def get_hashtag_videos(self, name: str, count: Optional[int] = None, cursor: Optional[str] = None) -> dict:
        """Read the videos of one TikTok hashtag, in the order of its hashtag page. Costs 0.25 credit per video.

        The order is the one of TikTok: popular videos, not newest first.

        Args:
            name: The hashtag, with or without the leading #, in any case.
            count: Videos on this page, 1 to 50. Default 30.
            cursor: next_cursor from the previous page.
        """
        if count is not None and not 1 <= count <= 50:
            return _bad_request("count must be from 1 to 50")
        return self.client.get(
            f"/v1/hashtags/{_seg(_hashtag(name))}/videos", {"count": self.client.cap(count), "cursor": cursor}
        )

    # --- sounds and playlists --------------------------------------------

    @_repairable
    def get_music(self, music_id: str) -> dict:
        """Read one TikTok sound (music) by id. Costs 1 credit.

        Gives the title, author, album, duration, whether it is an original
        sound, the account of the artist or of its maker, and the number of
        videos that use it (rounded by TikTok).

        Args:
            music_id: Numeric id of the sound, as a string: the number at the end
                of its address (tiktok.com/music/<name>-<id>), or music.id of a
                video. Example: 6696419263248336898
        """
        return self.client.get(f"/v1/music/{_numeric(music_id, 'music_id', 25)}")

    @_repairable
    def get_music_videos(self, music_id: str, count: Optional[int] = None, cursor: Optional[str] = None) -> dict:
        """Read the videos that use one TikTok sound, in the order of its sound page. Costs 0.25 credit per video.

        The order is the one of TikTok: popular videos, not newest first.

        Args:
            music_id: Numeric id of the sound, as a string.
            count: Videos on this page, 1 to 50. Default 30.
            cursor: next_cursor from the previous page.
        """
        if count is not None and not 1 <= count <= 50:
            return _bad_request("count must be from 1 to 50")
        return self.client.get(
            f"/v1/music/{_numeric(music_id, 'music_id', 25)}/videos",
            {"count": self.client.cap(count), "cursor": cursor},
        )

    @_repairable
    def get_playlist_videos(
        self, playlist_id: str, count: Optional[int] = None, cursor: Optional[str] = None
    ) -> dict:
        """Read the videos of one TikTok playlist, in its order. Costs 0.25 credit per video.

        Args:
            playlist_id: Numeric id of the playlist, as a string: the id of an
                entry of get_user_playlists, or the number at the end of the
                address of the playlist.
            count: Videos on this page, 1 to 50. Default 30.
            cursor: next_cursor from the previous page.
        """
        if count is not None and not 1 <= count <= 50:
            return _bad_request("count must be from 1 to 50")
        return self.client.get(
            f"/v1/playlists/{_numeric(playlist_id, 'playlist_id', 25)}/videos",
            {"count": self.client.cap(count), "cursor": cursor},
        )

    # --- search ----------------------------------------------------------

    def search_videos(self, query: str, count: Optional[int] = None, cursor: Optional[str] = None) -> dict:
        """Search TikTok videos: what the general search of TikTok (the "Top" tab) finds, in its order.

        Videos only: for accounts use search_users, for sounds search_music, for
        live rooms search_live, for hashtags search_hashtags. No filters or
        sorting. Costs 0.25 credit per video; a query with no result gives an empty
        list and costs nothing.

        Args:
            query: Words to search for, as typed in the search box of TikTok: 1 to
                100 characters after runs of spaces are made one. Example: street food
            count: Videos on this page, 1 to 50. Default 12. A page can come back
                shorter; next_cursor then continues with no gap.
            cursor: next_cursor from the previous page.
        """
        return self._search("videos", query, count, cursor)

    def search_users(self, query: str, count: Optional[int] = None, cursor: Optional[str] = None) -> dict:
        """Search TikTok accounts: what the account search of TikTok (the "Users" tab) finds, in its order.

        Each entry is a short profile: id, username, sec_uid, nickname, bio,
        avatar, verified, followers (rounded by TikTok) and likes. For the full,
        exact profile use get_user or get_users. Costs 0.25 credit per account; a
        query with no result gives an empty list and costs nothing.

        Args:
            query: Words to search for, as typed in the search box of TikTok: 1 to
                100 characters after runs of spaces are made one. Example: cooking
            count: Accounts on this page, 1 to 50. Default 10, the size of one
                TikTok page. A page can come back shorter; next_cursor then
                continues with no gap.
            cursor: next_cursor from the previous page.
        """
        return self._search("users", query, count, cursor)

    def search_music(self, query: str, count: Optional[int] = None, cursor: Optional[str] = None) -> dict:
        """Search TikTok sounds: what the sound search of TikTok (the "Sounds" tab) finds, in its order.

        Each entry is a short sound: id, title, author, album, duration, cover,
        whether it is an original sound, and the number of videos that use it
        when TikTok gives it. For the full sound use get_music, for its videos
        get_music_videos. Costs 0.25 credit per sound; a query with no result gives
        an empty list and costs nothing.

        Args:
            query: Words to search for, as typed in the search box of TikTok: 1 to
                100 characters after runs of spaces are made one. Example: lofi
            count: Sounds on this page, 1 to 50. Default 12, the size of one
                TikTok page. A page can come back shorter; next_cursor then
                continues with no gap.
            cursor: next_cursor from the previous page.
        """
        return self._search("music", query, count, cursor)

    def search_live(self, query: str, count: Optional[int] = None, cursor: Optional[str] = None) -> dict:
        """Search TikTok live rooms: what the live search of TikTok (the "LIVE" tab) finds, in its order.

        Each entry is a room: room id, title, viewers now, start time, cover and
        the account that hosts it. No stream addresses. Results change fast; the
        cache window is 1 minute. Costs 0.25 credit per room; a query with no
        result gives an empty list and costs nothing.

        Args:
            query: Words to search for, as typed in the search box of TikTok: 1 to
                100 characters after runs of spaces are made one. Example: cooking
            count: Rooms on this page, 1 to 50. Default 12.
            cursor: next_cursor from the previous page.
        """
        return self._search("live", query, count, cursor)

    def search_hashtags(self, query: str, count: Optional[int] = None) -> dict:
        """Search TikTok hashtags for a query, most used first.

        TikTok gives no hashtag search to a logged-out visitor, so this reads
        about 24 videos of the general search (search_videos) and ranks the
        hashtags of those videos: result_videos is how many of them use the
        hashtag, result_plays the sum of their plays. These are not the totals
        of TikTok: for the total views and videos of a hashtag use get_hashtag.
        No next page. Costs 0.25 credit per hashtag; a query with no result gives
        an empty list and costs nothing.

        Args:
            query: Words to search for, as typed in the search box of TikTok: 1 to
                100 characters after runs of spaces are made one. Example: street food
            count: Hashtags to return, 1 to 30. Default 10. There is no next page.
        """
        q = " ".join(str(query).split())
        if not q:
            return _bad_request("query must not be empty")
        if count is not None and not 1 <= count <= 30:
            return _bad_request("count must be from 1 to 30")
        return self.client.get("/v1/search/hashtags", {"query": q, "count": self.client.cap(count)})

    def _search(self, kind: str, query: str, count: Optional[int], cursor: Optional[str]) -> dict:
        q = " ".join(str(query).split())
        if not q:
            return _bad_request("query must not be empty")
        if count is not None and not 1 <= count <= 50:
            return _bad_request("count must be from 1 to 50")
        return self.client.get(
            f"/v1/search/{kind}", {"query": q, "count": self.client.cap(count), "cursor": cursor}
        )

    # --- account ---------------------------------------------------------

    def get_balance(self) -> dict:
        """Read the credits left on this key and its rate limit. Free.

        Call it before a large read to check the budget covers the plan.
        """
        return self.client.get("/v1/me")
