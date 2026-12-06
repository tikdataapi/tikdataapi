from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="MusicDetail")


@_attrs_define
class MusicDetail:
    """A sound (music) read by its id: the fields of `Music`, the sound of a video, and more. A sound is a
    published track (with an artist) or an original sound that an account made.

        Attributes:
            id (str):  Example: 6696419263248336898.
            title (str):  Example: Halo.
            copyrighted (bool): `true`: TikTok marks the sound as a licensed, copyrighted track.
            videos (int): Videos that use the sound. Rounded by TikTok (for example 73900). Example: 73900.
            collected_at (datetime.datetime): When we read this sound from TikTok. A sound from cache keeps the time of its
                own read. Example: 2026-12-03T19:30:00Z.
            author (str | Unset): The name of the artist or of the account that made the sound. Example: Beyoncé.
            original (bool | Unset): `true`: a sound that an account made, not a published track.
            duration (int | Unset): Seconds.
            cover_url (str | Unset): Signed image address; it stops working after some days.
            album (str | Unset): The album of a published track, when TikTok sends it.
            play_url (str | Unset): The audio file, when TikTok sends it. Signed address; it stops working after some days.
            artist_username (str | Unset): The username of the official account of the artist of a published track, when
                TikTok links one. Example: beyonce.
            author_username (str | Unset): The username of the account that made an original sound, when TikTok sends it.
    """

    id: str
    title: str
    copyrighted: bool
    videos: int
    collected_at: datetime.datetime
    author: str | Unset = UNSET
    original: bool | Unset = UNSET
    duration: int | Unset = UNSET
    cover_url: str | Unset = UNSET
    album: str | Unset = UNSET
    play_url: str | Unset = UNSET
    artist_username: str | Unset = UNSET
    author_username: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        title = self.title

        copyrighted = self.copyrighted

        videos = self.videos

        collected_at = self.collected_at.isoformat()

        author = self.author

        original = self.original

        duration = self.duration

        cover_url = self.cover_url

        album = self.album

        play_url = self.play_url

        artist_username = self.artist_username

        author_username = self.author_username

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "title": title,
                "copyrighted": copyrighted,
                "videos": videos,
                "collected_at": collected_at,
            }
        )
        if author is not UNSET:
            field_dict["author"] = author
        if original is not UNSET:
            field_dict["original"] = original
        if duration is not UNSET:
            field_dict["duration"] = duration
        if cover_url is not UNSET:
            field_dict["cover_url"] = cover_url
        if album is not UNSET:
            field_dict["album"] = album
        if play_url is not UNSET:
            field_dict["play_url"] = play_url
        if artist_username is not UNSET:
            field_dict["artist_username"] = artist_username
        if author_username is not UNSET:
            field_dict["author_username"] = author_username

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        title = d.pop("title")

        copyrighted = d.pop("copyrighted")

        videos = d.pop("videos")

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        author = d.pop("author", UNSET)

        original = d.pop("original", UNSET)

        duration = d.pop("duration", UNSET)

        cover_url = d.pop("cover_url", UNSET)

        album = d.pop("album", UNSET)

        play_url = d.pop("play_url", UNSET)

        artist_username = d.pop("artist_username", UNSET)

        author_username = d.pop("author_username", UNSET)

        music_detail = cls(
            id=id,
            title=title,
            copyrighted=copyrighted,
            videos=videos,
            collected_at=collected_at,
            author=author,
            original=original,
            duration=duration,
            cover_url=cover_url,
            album=album,
            play_url=play_url,
            artist_username=artist_username,
            author_username=author_username,
        )

        music_detail.additional_properties = d
        return music_detail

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
