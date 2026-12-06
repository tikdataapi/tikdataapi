from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="MusicSummary")


@_attrs_define
class MusicSummary:
    """A sound in the results of a sound search: a short sound, what the sound search of TikTok sends. For
    the full sound, read `/v1/music/{id}`; for its videos, `/v1/music/{id}/videos`.

        Attributes:
            id (str): The id of the sound, as for `/v1/music/{id}`. Example: 6696419263248336898.
            title (str):  Example: Halo.
            author (str): The name of the artist or of the account that made the sound. Example: Beyoncé.
            collected_at (datetime.datetime): When we read this entry from TikTok. An entry from cache keeps the time of its
                own read. Example: 2026-12-03T19:45:00Z.
            album (str | Unset): The album of a published track, when TikTok sends it.
            duration (int | Unset): Seconds, when TikTok sends it.
            cover_url (str | Unset): Signed image address; it stops working after some days.
            original (bool | Unset): `true`: a sound that an account made, not a published track. Absent when TikTok does
                not say.
            videos (int | Unset): Videos that use the sound, when the search result carries the count. Rounded by TikTok.
    """

    id: str
    title: str
    author: str
    collected_at: datetime.datetime
    album: str | Unset = UNSET
    duration: int | Unset = UNSET
    cover_url: str | Unset = UNSET
    original: bool | Unset = UNSET
    videos: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        title = self.title

        author = self.author

        collected_at = self.collected_at.isoformat()

        album = self.album

        duration = self.duration

        cover_url = self.cover_url

        original = self.original

        videos = self.videos

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "title": title,
                "author": author,
                "collected_at": collected_at,
            }
        )
        if album is not UNSET:
            field_dict["album"] = album
        if duration is not UNSET:
            field_dict["duration"] = duration
        if cover_url is not UNSET:
            field_dict["cover_url"] = cover_url
        if original is not UNSET:
            field_dict["original"] = original
        if videos is not UNSET:
            field_dict["videos"] = videos

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        title = d.pop("title")

        author = d.pop("author")

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        album = d.pop("album", UNSET)

        duration = d.pop("duration", UNSET)

        cover_url = d.pop("cover_url", UNSET)

        original = d.pop("original", UNSET)

        videos = d.pop("videos", UNSET)

        music_summary = cls(
            id=id,
            title=title,
            author=author,
            collected_at=collected_at,
            album=album,
            duration=duration,
            cover_url=cover_url,
            original=original,
            videos=videos,
        )

        music_summary.additional_properties = d
        return music_summary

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
