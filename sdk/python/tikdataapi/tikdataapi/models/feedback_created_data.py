from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..models.feedback_created_data_kind import FeedbackCreatedDataKind
from ..models.feedback_created_data_status import FeedbackCreatedDataStatus

T = TypeVar("T", bound="FeedbackCreatedData")


@_attrs_define
class FeedbackCreatedData:
    """
    Attributes:
        id (str):  Example: fb_3f9a1c0d2b4e6f70.
        kind (FeedbackCreatedDataKind):
        status (FeedbackCreatedDataStatus):
        created_at (datetime.datetime):
    """

    id: str
    kind: FeedbackCreatedDataKind
    status: FeedbackCreatedDataStatus
    created_at: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        kind = self.kind.value

        status = self.status.value

        created_at = self.created_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "kind": kind,
                "status": status,
                "created_at": created_at,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        d = dict(src_dict)
        id = d.pop("id")

        kind = FeedbackCreatedDataKind(d.pop("kind"))

        status = FeedbackCreatedDataStatus(d.pop("status"))

        created_at = datetime.datetime.fromisoformat(d.pop("created_at"))

        feedback_created_data = cls(
            id=id,
            kind=kind,
            status=status,
            created_at=created_at,
        )

        feedback_created_data.additional_properties = d
        return feedback_created_data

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
