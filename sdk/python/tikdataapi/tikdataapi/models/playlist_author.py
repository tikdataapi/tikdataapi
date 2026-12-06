from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

T = TypeVar("T", bound="PlaylistAuthor")


@_attrs_define
class PlaylistAuthor:
    """The account that made a playlist.

    Attributes:
        id (str):  Example: 107955.
        username (str):  Example: tiktok.
        sec_uid (str):  Example: MS4wLjABAAAAv7iSuuXDJGDvJkmH_vz1qkDZYo1apxgzaxdBSeIuPiM.
        nickname (str):  Example: TikTok.
    """

    id: str
    username: str
    sec_uid: str
    nickname: str
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        username = self.username

        sec_uid = self.sec_uid

        nickname = self.nickname

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "username": username,
                "sec_uid": sec_uid,
                "nickname": nickname,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        username = d.pop("username")

        sec_uid = d.pop("sec_uid")

        nickname = d.pop("nickname")

        playlist_author = cls(
            id=id,
            username=username,
            sec_uid=sec_uid,
            nickname=nickname,
        )

        playlist_author.additional_properties = d
        return playlist_author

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
