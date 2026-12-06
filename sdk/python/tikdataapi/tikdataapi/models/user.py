from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="User")


@_attrs_define
class User:
    """An account. The counts (`followers`, `following`, `likes`, `videos`) are exact in a profile that you
    read with `/v1/users/{user}` or `/v1/users/batch`. In the `author` of a video, TikTok sends them
    rounded, and in an entry of a follower or following list they may be rounded: read the profile for the
    exact counts.

        Attributes:
            id (str): The numeric account id. It stays the same when the username changes. Example: 107955.
            username (str): The name after the @ in the address of the profile. Example: tiktok.
            sec_uid (str): The second, long account id of TikTok. It stays the same when the username changes. Every
                endpoint
                that takes a username also takes this id, and then needs no lookup of the profile.
                 Example: MS4wLjABAAAAv7iSuuXDJGDvJkmH_vz1qkDZYo1apxgzaxdBSeIuPiM.
            nickname (str): The display name.
            followers (int):
            following (int):
            likes (int): The likes on all videos of the account.
            videos (int): The public videos of the account.
            collected_at (datetime.datetime): When we read this profile from TikTok: UTC, whole seconds. The counts and the
                texts are those of that
                moment. A profile from cache (`"cache": "hit"`) keeps the time of its own read; `fresh=true`
                gives a new read and a new time.
                 Example: 2026-12-02T08:55:12Z.
            bio (str | Unset):
            bio_link (str | Unset): The link on the profile, when the account has one.
            avatar_url (str | Unset): An address on the TikTok image servers. It carries a signature and stops working after
                some days:
                store the image, not the address.
            verified (bool | Unset):
            private (bool | Unset): `true`: TikTok shows the profile, but not its videos, to a reader who does not follow
                the account.
                The video list of a private account is empty and costs nothing.
            language (str | Unset): The language of the account, when TikTok sends it.
            friends (int | Unset): Accounts that follow this account and that it follows. Absent when TikTok does not send
                it.
    """

    id: str
    username: str
    sec_uid: str
    nickname: str
    followers: int
    following: int
    likes: int
    videos: int
    collected_at: datetime.datetime
    bio: str | Unset = UNSET
    bio_link: str | Unset = UNSET
    avatar_url: str | Unset = UNSET
    verified: bool | Unset = UNSET
    private: bool | Unset = UNSET
    language: str | Unset = UNSET
    friends: int | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        username = self.username

        sec_uid = self.sec_uid

        nickname = self.nickname

        followers = self.followers

        following = self.following

        likes = self.likes

        videos = self.videos

        collected_at = self.collected_at.isoformat()

        bio = self.bio

        bio_link = self.bio_link

        avatar_url = self.avatar_url

        verified = self.verified

        private = self.private

        language = self.language

        friends = self.friends

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "username": username,
                "sec_uid": sec_uid,
                "nickname": nickname,
                "followers": followers,
                "following": following,
                "likes": likes,
                "videos": videos,
                "collected_at": collected_at,
            }
        )
        if bio is not UNSET:
            field_dict["bio"] = bio
        if bio_link is not UNSET:
            field_dict["bio_link"] = bio_link
        if avatar_url is not UNSET:
            field_dict["avatar_url"] = avatar_url
        if verified is not UNSET:
            field_dict["verified"] = verified
        if private is not UNSET:
            field_dict["private"] = private
        if language is not UNSET:
            field_dict["language"] = language
        if friends is not UNSET:
            field_dict["friends"] = friends

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        username = d.pop("username")

        sec_uid = d.pop("sec_uid")

        nickname = d.pop("nickname")

        followers = d.pop("followers")

        following = d.pop("following")

        likes = d.pop("likes")

        videos = d.pop("videos")

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        bio = d.pop("bio", UNSET)

        bio_link = d.pop("bio_link", UNSET)

        avatar_url = d.pop("avatar_url", UNSET)

        verified = d.pop("verified", UNSET)

        private = d.pop("private", UNSET)

        language = d.pop("language", UNSET)

        friends = d.pop("friends", UNSET)

        user = cls(
            id=id,
            username=username,
            sec_uid=sec_uid,
            nickname=nickname,
            followers=followers,
            following=following,
            likes=likes,
            videos=videos,
            collected_at=collected_at,
            bio=bio,
            bio_link=bio_link,
            avatar_url=avatar_url,
            verified=verified,
            private=private,
            language=language,
            friends=friends,
        )

        user.additional_properties = d
        return user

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
