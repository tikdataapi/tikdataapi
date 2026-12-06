from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="HashtagSummary")


@_attrs_define
class HashtagSummary:
    """A hashtag found by hashtag search. TikTok gives a logged-out visitor no hashtag search, so the
    counts are of the videos of the general search for the query, not of all of TikTok. For the totals of
    TikTok (all videos, all views), read `/v1/hashtags/{name}`.

        Attributes:
            name (str): Without `#`, in lower case: the name that `/v1/hashtags/{name}` takes. Example: recipe.
            url (str):  Example: https://www.tiktok.com/tag/recipe.
            result_videos (int): The videos of the search results that use this hashtag. Example: 6.
            result_plays (int): The sum of the plays of those videos. Example: 18400000.
            collected_at (datetime.datetime): When we read the newest of those videos from TikTok. Example:
                2026-12-03T20:00:00Z.
    """

    name: str
    url: str
    result_videos: int
    result_plays: int
    collected_at: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        name = self.name

        url = self.url

        result_videos = self.result_videos

        result_plays = self.result_plays

        collected_at = self.collected_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "name": name,
                "url": url,
                "result_videos": result_videos,
                "result_plays": result_plays,
                "collected_at": collected_at,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        name = d.pop("name")

        url = d.pop("url")

        result_videos = d.pop("result_videos")

        result_plays = d.pop("result_plays")

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        hashtag_summary = cls(
            name=name,
            url=url,
            result_videos=result_videos,
            result_plays=result_plays,
            collected_at=collected_at,
        )

        hashtag_summary.additional_properties = d
        return hashtag_summary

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
