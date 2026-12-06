from __future__ import annotations

from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

T = TypeVar("T", bound="CommentAuthor")


@_attrs_define
class CommentAuthor:
    """
    Attributes:
        id (str):
        username (str):
        nickname (str):
        sec_uid (str | Unset):
        avatar_url (str | Unset): Signed address; it stops working after some days.
    """

    id: str
    username: str
    nickname: str
    sec_uid: str | Unset = UNSET
    avatar_url: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        username = self.username

        nickname = self.nickname

        sec_uid = self.sec_uid

        avatar_url = self.avatar_url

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
        if avatar_url is not UNSET:
            field_dict["avatar_url"] = avatar_url

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        username = d.pop("username")

        nickname = d.pop("nickname")

        sec_uid = d.pop("sec_uid", UNSET)

        avatar_url = d.pop("avatar_url", UNSET)

        comment_author = cls(
            id=id,
            username=username,
            nickname=nickname,
            sec_uid=sec_uid,
            avatar_url=avatar_url,
        )

        comment_author.additional_properties = d
        return comment_author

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
