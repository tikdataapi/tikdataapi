from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.video_type import VideoType
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.music import Music
    from ..models.user import User


T = TypeVar("T", bound="Video")


@_attrs_define
class Video:
    """
    Attributes:
        id (str):  Example: 7106594312292453675.
        url (str):  Example: https://www.tiktok.com/@tiktok/video/7106594312292453675.
        description (str): The caption as written, with its hashtags and mentions.
        created_at (datetime.datetime): When the video was posted.
        collected_at (datetime.datetime): When we read this video from TikTok: UTC, whole seconds. The counts (`plays`,
            `likes` ...) are those
            of that moment, and the video was there at that moment. A video from cache (`"cache": "hit"`) keeps
            the time of its own read, so the videos of one page can have different times; `fresh=true` gives
            a new read and a new time.
             Example: 2026-12-02T08:55:12Z.
        author (User): An account. The counts (`followers`, `following`, `likes`, `videos`) are exact in a profile that
            you
            read with `/v1/users/{user}` or `/v1/users/batch`. In the `author` of a video, TikTok sends them
            rounded, and in an entry of a follower or following list they may be rounded: read the profile for the
            exact counts.
        type_ (VideoType | Unset): `photo`: a photo post (a set of images with a sound). Then `duration` is the length
            of the sound.
        lang (str | Unset): The language of the caption, when TikTok sends it.
        duration (int | Unset): Seconds.
        width (int | Unset):
        height (int | Unset):
        cover_url (str | Unset): The still image. Signed address; it stops working after some days.
        plays (int | Unset): TikTok rounds a count of 10,000 or more to hundreds. The same is true for `likes`,
            `comments` and `shares`.
        likes (int | Unset): Rounded to hundreds from 10,000, as `plays`.
        comments (int | Unset): Rounded to hundreds from 10,000, as `plays`.
        shares (int | Unset): Rounded to hundreds from 10,000, as `plays`.
        saves (int | Unset): How many times the video was added to favorites. Exact: TikTok does not round it.
        music (Music | Unset):
        hashtags (list[str] | Unset): Hashtag names without `#`.
        mentions (list[str] | Unset): Usernames without `@`.
        location (str | Unset): The country where the video was posted, a two-letter code such as `US`, when TikTok
            sends it.
        is_ad (bool | Unset):
        is_pinned (bool | Unset): On a video list of an account: `true` for a video the account pinned on top. TikTok
            puts pinned videos first.
    """

    id: str
    url: str
    description: str
    created_at: datetime.datetime
    collected_at: datetime.datetime
    author: User
    type_: VideoType | Unset = UNSET
    lang: str | Unset = UNSET
    duration: int | Unset = UNSET
    width: int | Unset = UNSET
    height: int | Unset = UNSET
    cover_url: str | Unset = UNSET
    plays: int | Unset = UNSET
    likes: int | Unset = UNSET
    comments: int | Unset = UNSET
    shares: int | Unset = UNSET
    saves: int | Unset = UNSET
    music: Music | Unset = UNSET
    hashtags: list[str] | Unset = UNSET
    mentions: list[str] | Unset = UNSET
    location: str | Unset = UNSET
    is_ad: bool | Unset = UNSET
    is_pinned: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        url = self.url

        description = self.description

        created_at = self.created_at.isoformat()

        collected_at = self.collected_at.isoformat()

        author = self.author.to_dict()

        type_: str | Unset = UNSET
        if not isinstance(self.type_, Unset):
            type_ = self.type_.value

        lang = self.lang

        duration = self.duration

        width = self.width

        height = self.height

        cover_url = self.cover_url

        plays = self.plays

        likes = self.likes

        comments = self.comments

        shares = self.shares

        saves = self.saves

        music: dict[str, Any] | Unset = UNSET
        if not isinstance(self.music, Unset):
            music = self.music.to_dict()

        hashtags: list[str] | Unset = UNSET
        if not isinstance(self.hashtags, Unset):
            hashtags = self.hashtags

        mentions: list[str] | Unset = UNSET
        if not isinstance(self.mentions, Unset):
            mentions = self.mentions

        location = self.location

        is_ad = self.is_ad

        is_pinned = self.is_pinned

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "url": url,
                "description": description,
                "created_at": created_at,
                "collected_at": collected_at,
                "author": author,
            }
        )
        if type_ is not UNSET:
            field_dict["type"] = type_
        if lang is not UNSET:
            field_dict["lang"] = lang
        if duration is not UNSET:
            field_dict["duration"] = duration
        if width is not UNSET:
            field_dict["width"] = width
        if height is not UNSET:
            field_dict["height"] = height
        if cover_url is not UNSET:
            field_dict["cover_url"] = cover_url
        if plays is not UNSET:
            field_dict["plays"] = plays
        if likes is not UNSET:
            field_dict["likes"] = likes
        if comments is not UNSET:
            field_dict["comments"] = comments
        if shares is not UNSET:
            field_dict["shares"] = shares
        if saves is not UNSET:
            field_dict["saves"] = saves
        if music is not UNSET:
            field_dict["music"] = music
        if hashtags is not UNSET:
            field_dict["hashtags"] = hashtags
        if mentions is not UNSET:
            field_dict["mentions"] = mentions
        if location is not UNSET:
            field_dict["location"] = location
        if is_ad is not UNSET:
            field_dict["is_ad"] = is_ad
        if is_pinned is not UNSET:
            field_dict["is_pinned"] = is_pinned

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.music import Music  # noqa: PLC0415
        from ..models.user import User  # noqa: PLC0415

        d = dict(src_dict)
        id = d.pop("id")

        url = d.pop("url")

        description = d.pop("description")

        created_at = datetime.datetime.fromisoformat(d.pop("created_at"))

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        author = User.from_dict(d.pop("author"))

        _type_ = d.pop("type", UNSET)
        type_: VideoType | Unset
        if isinstance(_type_, Unset):
            type_ = UNSET
        else:
            type_ = VideoType(_type_)

        lang = d.pop("lang", UNSET)

        duration = d.pop("duration", UNSET)

        width = d.pop("width", UNSET)

        height = d.pop("height", UNSET)

        cover_url = d.pop("cover_url", UNSET)

        plays = d.pop("plays", UNSET)

        likes = d.pop("likes", UNSET)

        comments = d.pop("comments", UNSET)

        shares = d.pop("shares", UNSET)

        saves = d.pop("saves", UNSET)

        _music = d.pop("music", UNSET)
        music: Music | Unset
        if isinstance(_music, Unset):
            music = UNSET
        else:
            music = Music.from_dict(_music)

        hashtags = cast(list[str], d.pop("hashtags", UNSET))

        mentions = cast(list[str], d.pop("mentions", UNSET))

        location = d.pop("location", UNSET)

        is_ad = d.pop("is_ad", UNSET)

        is_pinned = d.pop("is_pinned", UNSET)

        video = cls(
            id=id,
            url=url,
            description=description,
            created_at=created_at,
            collected_at=collected_at,
            author=author,
            type_=type_,
            lang=lang,
            duration=duration,
            width=width,
            height=height,
            cover_url=cover_url,
            plays=plays,
            likes=likes,
            comments=comments,
            shares=shares,
            saves=saves,
            music=music,
            hashtags=hashtags,
            mentions=mentions,
            location=location,
            is_ad=is_ad,
            is_pinned=is_pinned,
        )

        video.additional_properties = d
        return video

    @property
    def additional_keys(self) -> list[str]:
        return list(self.additional_properties.keys())

    def __getitem__(self, key: str) -> Any:
        return self.additional_properties[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.additional_properties[key] = value

    def __delitem__(self, key: str) -> None:
        del self.additional_properties[key]

    def __contains__(self, key: str) -> bool:
        return key in self.additional_properties
