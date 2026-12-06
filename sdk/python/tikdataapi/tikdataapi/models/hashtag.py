from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="Hashtag")


@_attrs_define
class Hashtag:
    """
    Attributes:
        id (str):  Example: 1636.
        name (str): Without `#`. Example: fyp.
        videos (int): Videos with this hashtag.
        views (int): Plays of all videos with this hashtag.
        collected_at (datetime.datetime): When we read this hashtag from TikTok. A hashtag from cache keeps the time of
            its own read. Example: 2026-12-02T08:55:12Z.
        url (str | Unset):  Example: https://www.tiktok.com/tag/fyp.
        description (str | Unset):
        cover_url (str | Unset): Signed address; it stops working after some days.
    """

    id: str
    name: str
    videos: int
    views: int
    collected_at: datetime.datetime
    url: str | Unset = UNSET
    description: str | Unset = UNSET
    cover_url: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        name = self.name

        videos = self.videos

        views = self.views

        collected_at = self.collected_at.isoformat()

        url = self.url

        description = self.description

        cover_url = self.cover_url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "name": name,
                "videos": videos,
                "views": views,
                "collected_at": collected_at,
            }
        )
        if url is not UNSET:
            field_dict["url"] = url
        if description is not UNSET:
            field_dict["description"] = description
        if cover_url is not UNSET:
            field_dict["cover_url"] = cover_url

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        name = d.pop("name")

        videos = d.pop("videos")

        views = d.pop("views")

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        url = d.pop("url", UNSET)

        description = d.pop("description", UNSET)

        cover_url = d.pop("cover_url", UNSET)

        hashtag = cls(
            id=id,
            name=name,
            videos=videos,
            views=views,
            collected_at=collected_at,
            url=url,
            description=description,
            cover_url=cover_url,
        )

        hashtag.additional_properties = d
        return hashtag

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
