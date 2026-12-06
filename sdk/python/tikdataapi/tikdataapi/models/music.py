from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="Music")


@_attrs_define
class Music:
    """
    Attributes:
        id (str):
        title (str):
        author (str | Unset): The name of the artist or of the account that made the sound.
        original (bool | Unset): `true`: a sound that an account made, not a published track.
        duration (int | Unset): Seconds.
        cover_url (str | Unset): Signed image address; it stops working after some days.
    """

    id: str
    title: str
    author: str | Unset = UNSET
    original: bool | Unset = UNSET
    duration: int | Unset = UNSET
    cover_url: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        title = self.title

        author = self.author

        original = self.original

        duration = self.duration

        cover_url = self.cover_url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "title": title,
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

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        title = d.pop("title")

        author = d.pop("author", UNSET)

        original = d.pop("original", UNSET)

        duration = d.pop("duration", UNSET)

        cover_url = d.pop("cover_url", UNSET)

        music = cls(
            id=id,
            title=title,
            author=author,
            original=original,
            duration=duration,
            cover_url=cover_url,
        )

        music.additional_properties = d
        return music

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
