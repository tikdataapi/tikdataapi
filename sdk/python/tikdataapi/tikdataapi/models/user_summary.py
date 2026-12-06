from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="UserSummary")


@_attrs_define
class UserSummary:
    """An account in the results of an account search: a short profile, what the account search of TikTok
    sends. It is not a `User`: it has no `following`, `videos`, `private`, `bio_link` or `language`. For
    the full profile with exact counts, read `/v1/users/{user}`, or `/v1/users/batch` for up to 100
    accounts in one call.

        Attributes:
            id (str): The numeric account id. It stays the same when the username changes. Example: 107955.
            username (str): The name after the @ in the address of the profile. Example: tiktok.
            sec_uid (str): The second, long account id of TikTok. It stays the same when the username changes. Every
                endpoint
                that takes a username also takes this id, and then needs no lookup of the profile.
                 Example: MS4wLjABAAAAv7iSuuXDJGDvJkmH_vz1qkDZYo1apxgzaxdBSeIuPiM.
            nickname (str): The display name. Example: TikTok.
            bio (str):  Example: Your next discovery is waiting on TikTok..
            verified (bool): `true` when TikTok marks the account as verified. This includes its "Popular creator" mark and
                the
                marks of institutions.
            followers (int): Rounded by TikTok (for example 1100000). `/v1/users/{user}` gives the exact count. Example:
                97400000.
            likes (int): The likes on all videos of the account. Not rounded. Example: 470139938.
            collected_at (datetime.datetime): When we read this entry from TikTok: UTC, whole seconds. An entry from cache
                (`"cache": "hit"`)
                keeps the time of its own read.
                 Example: 2026-12-02T21:42:29Z.
            avatar_url (str | Unset): The small avatar (100x100), on the TikTok image servers. The address carries a
                signature and stops
                working after some days: store the image, not the address. Absent when TikTok sends none.
    """

    id: str
    username: str
    sec_uid: str
    nickname: str
    bio: str
    verified: bool
    followers: int
    likes: int
    collected_at: datetime.datetime
    avatar_url: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        username = self.username

        sec_uid = self.sec_uid

        nickname = self.nickname

        bio = self.bio

        verified = self.verified

        followers = self.followers

        likes = self.likes

        collected_at = self.collected_at.isoformat()

        avatar_url = self.avatar_url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "username": username,
                "sec_uid": sec_uid,
                "nickname": nickname,
                "bio": bio,
                "verified": verified,
                "followers": followers,
                "likes": likes,
                "collected_at": collected_at,
            }
        )
        if avatar_url is not UNSET:
            field_dict["avatar_url"] = avatar_url

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        username = d.pop("username")

        sec_uid = d.pop("sec_uid")

        nickname = d.pop("nickname")

        bio = d.pop("bio")

        verified = d.pop("verified")

        followers = d.pop("followers")

        likes = d.pop("likes")

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        avatar_url = d.pop("avatar_url", UNSET)

        user_summary = cls(
            id=id,
            username=username,
            sec_uid=sec_uid,
            nickname=nickname,
            bio=bio,
            verified=verified,
            followers=followers,
            likes=likes,
            collected_at=collected_at,
            avatar_url=avatar_url,
        )

        user_summary.additional_properties = d
        return user_summary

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
