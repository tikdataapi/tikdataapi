from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.playlist_author import PlaylistAuthor


T = TypeVar("T", bound="Playlist")


@_attrs_define
class Playlist:
    """A playlist that an account made (TikTok calls it a "mix"). Read its videos with
    `/v1/playlists/{id}/videos`.

        Attributes:
            id (str):  Example: 7681171537575824159.
            name (str):  Example: Songs Of The Summer 2026.
            videos (int): Videos in the playlist. Example: 3.
            author (PlaylistAuthor): The account that made a playlist.
            collected_at (datetime.datetime): When we read this entry from TikTok. An entry from cache keeps the time of its
                own read. Example: 2026-12-03T19:30:00Z.
            cover_url (str | Unset): Signed image address; it stops working after some days.
    """

    id: str
    name: str
    videos: int
    author: PlaylistAuthor
    collected_at: datetime.datetime
    cover_url: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        name = self.name

        videos = self.videos

        author = self.author.to_dict()

        collected_at = self.collected_at.isoformat()

        cover_url = self.cover_url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "name": name,
                "videos": videos,
                "author": author,
                "collected_at": collected_at,
            }
        )
        if cover_url is not UNSET:
            field_dict["cover_url"] = cover_url

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.playlist_author import PlaylistAuthor  # noqa: PLC0415

        d = dict(src_dict)
        id = d.pop("id")

        name = d.pop("name")

        videos = d.pop("videos")

        author = PlaylistAuthor.from_dict(d.pop("author"))

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        cover_url = d.pop("cover_url", UNSET)

        playlist = cls(
            id=id,
            name=name,
            videos=videos,
            author=author,
            collected_at=collected_at,
            cover_url=cover_url,
        )

        playlist.additional_properties = d
        return playlist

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
