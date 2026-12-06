from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="LiveRoomAuthor")


@_attrs_define
class LiveRoomAuthor:
    """The account that hosts a live room.

    Attributes:
        id (str):  Example: 107955.
        username (str):  Example: tiktok.
        nickname (str):  Example: TikTok.
        sec_uid (str | Unset): Absent when TikTok does not send it. Example:
            MS4wLjABAAAAv7iSuuXDJGDvJkmH_vz1qkDZYo1apxgzaxdBSeIuPiM.
    """

    id: str
    username: str
    nickname: str
    sec_uid: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        username = self.username

        nickname = self.nickname

        sec_uid = self.sec_uid

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "username": username,
                "nickname": nickname,
            }
        )
        if sec_uid is not UNSET:
            field_dict["sec_uid"] = sec_uid

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        username = d.pop("username")

        nickname = d.pop("nickname")

        sec_uid = d.pop("sec_uid", UNSET)

        live_room_author = cls(
            id=id,
            username=username,
            nickname=nickname,
            sec_uid=sec_uid,
        )

        live_room_author.additional_properties = d
        return live_room_author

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
