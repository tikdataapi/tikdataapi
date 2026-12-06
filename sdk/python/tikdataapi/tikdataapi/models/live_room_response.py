from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar
from uuid import UUID

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.meta_cache import MetaCache
from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.live_room import LiveRoom


T = TypeVar("T", bound="LiveRoomResponse")


@_attrs_define
class LiveRoomResponse:
    """
    Attributes:
        items (int): Objects returned.
        credits_charged (float):  Example: 16.
        balance_remaining (float):  Example: 79984.
        cache (MetaCache): `miss`: read from TikTok, normal price. `hit`: from cache, half price. `bypass`: `fresh=true`
            skipped a cached copy, 2x. A page that has cached and new items is `miss` (or `bypass`), and each item costs the
            price of its own source; `hit` means all of it came from cache.
        request_id (UUID):
        data (LiveRoom): A live room of TikTok: an entry of a live search, or the live state of an account. No stream
            addresses. For an account that is not live, `live` is `false` and the room fields (`room_id`,
            `title`, `viewers`, `started_at`, `cover_url`) are absent.
        next_cursor (str | Unset):
    """

    items: int
    credits_charged: float
    balance_remaining: float
    cache: MetaCache
    request_id: UUID
    data: LiveRoom
    next_cursor: str | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        items = self.items

        credits_charged = self.credits_charged

        balance_remaining = self.balance_remaining

        cache = self.cache.value

        request_id = str(self.request_id)

        data = self.data.to_dict()

        next_cursor = self.next_cursor

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "items": items,
                "credits_charged": credits_charged,
                "balance_remaining": balance_remaining,
                "cache": cache,
                "request_id": request_id,
                "data": data,
            }
        )
        if next_cursor is not UNSET:
            field_dict["next_cursor"] = next_cursor

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.live_room import LiveRoom  # noqa: PLC0415

        d = dict(src_dict)
        items = d.pop("items")

        credits_charged = d.pop("credits_charged")

        balance_remaining = d.pop("balance_remaining")

        cache = MetaCache(d.pop("cache"))

        request_id = UUID(d.pop("request_id"))

        data = LiveRoom.from_dict(d.pop("data"))

        next_cursor = d.pop("next_cursor", UNSET)

        live_room_response = cls(
            items=items,
            credits_charged=credits_charged,
            balance_remaining=balance_remaining,
            cache=cache,
            request_id=request_id,
            data=data,
            next_cursor=next_cursor,
        )

        live_room_response.additional_properties = d
        return live_room_response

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
