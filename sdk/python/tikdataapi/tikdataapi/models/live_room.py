from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.live_room_author import LiveRoomAuthor


T = TypeVar("T", bound="LiveRoom")


@_attrs_define
class LiveRoom:
    """A live room of TikTok: an entry of a live search, or the live state of an account. No stream
    addresses. For an account that is not live, `live` is `false` and the room fields (`room_id`,
    `title`, `viewers`, `started_at`, `cover_url`) are absent.

        Attributes:
            live (bool): `true`: the room is live now.
            author (LiveRoomAuthor): The account that hosts a live room.
            collected_at (datetime.datetime): When we read this room from TikTok. A room from cache keeps the time of its
                own read. Example: 2026-12-03T19:45:00Z.
            room_id (str | Unset): The id of the room. Absent when the account is not live. Example: 7578012345678901234.
            title (str | Unset):  Example: Cooking dinner.
            viewers (int | Unset): Viewers in the room now. Example: 1250.
            started_at (datetime.datetime | Unset): When the live began. Example: 2026-12-03T19:02:11Z.
            cover_url (str | Unset): Signed image address; it stops working after some days.
    """

    live: bool
    author: LiveRoomAuthor
    collected_at: datetime.datetime
    room_id: str | Unset = UNSET
    title: str | Unset = UNSET
    viewers: int | Unset = UNSET
    started_at: datetime.datetime | Unset = UNSET
    cover_url: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        live = self.live

        author = self.author.to_dict()

        collected_at = self.collected_at.isoformat()

        room_id = self.room_id

        title = self.title

        viewers = self.viewers

        started_at: str | Unset = UNSET
        if not isinstance(self.started_at, Unset):
            started_at = self.started_at.isoformat()

        cover_url = self.cover_url

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "live": live,
                "author": author,
                "collected_at": collected_at,
            }
        )
        if room_id is not UNSET:
            field_dict["room_id"] = room_id
        if title is not UNSET:
            field_dict["title"] = title
        if viewers is not UNSET:
            field_dict["viewers"] = viewers
        if started_at is not UNSET:
            field_dict["started_at"] = started_at
        if cover_url is not UNSET:
            field_dict["cover_url"] = cover_url

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.live_room_author import LiveRoomAuthor  # noqa: PLC0415

        d = dict(src_dict)
        live = d.pop("live")

        author = LiveRoomAuthor.from_dict(d.pop("author"))

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        room_id = d.pop("room_id", UNSET)

        title = d.pop("title", UNSET)

        viewers = d.pop("viewers", UNSET)

        _started_at = d.pop("started_at", UNSET)
        started_at: datetime.datetime | Unset
        if isinstance(_started_at, Unset):
            started_at = UNSET
        else:
            started_at = datetime.datetime.fromisoformat(_started_at)

        cover_url = d.pop("cover_url", UNSET)

        live_room = cls(
            live=live,
            author=author,
            collected_at=collected_at,
            room_id=room_id,
            title=title,
            viewers=viewers,
            started_at=started_at,
            cover_url=cover_url,
        )

        live_room.additional_properties = d
        return live_room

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
