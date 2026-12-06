from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from attrs import define as _attrs_define
from attrs import field as _attrs_field

from ..types import UNSET, Unset

if TYPE_CHECKING:
    from ..models.comment_author import CommentAuthor


T = TypeVar("T", bound="Comment")


@_attrs_define
class Comment:
    """
    Attributes:
        id (str):  Example: 7444093498376454914.
        video_id (str):
        text (str):
        created_at (datetime.datetime):
        likes (int):
        replies (int): Replies to this comment. 0 on a reply.
        author (CommentAuthor):
        collected_at (datetime.datetime): When we read this comment from TikTok. A comment from cache keeps the time of
            its own read. Example: 2026-12-02T08:55:12Z.
        reply_to_id (str | Unset): On a reply: the id of the comment that it answers. Absent on a comment of the video.
        lang (str | Unset): The language of the text, when TikTok sends it.
        liked_by_author (bool | Unset): `true`: the author of the video liked this comment.
        pinned (bool | Unset): `true`: the author of the video pinned this comment on top.
    """

    id: str
    video_id: str
    text: str
    created_at: datetime.datetime
    likes: int
    replies: int
    author: CommentAuthor
    collected_at: datetime.datetime
    reply_to_id: str | Unset = UNSET
    lang: str | Unset = UNSET
    liked_by_author: bool | Unset = UNSET
    pinned: bool | Unset = UNSET
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        id = self.id

        video_id = self.video_id

        text = self.text

        created_at = self.created_at.isoformat()

        likes = self.likes

        replies = self.replies

        author = self.author.to_dict()

        collected_at = self.collected_at.isoformat()

        reply_to_id = self.reply_to_id

        lang = self.lang

        liked_by_author = self.liked_by_author

        pinned = self.pinned

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "id": id,
                "video_id": video_id,
                "text": text,
                "created_at": created_at,
                "likes": likes,
                "replies": replies,
                "author": author,
                "collected_at": collected_at,
            }
        )
        if reply_to_id is not UNSET:
            field_dict["reply_to_id"] = reply_to_id
        if lang is not UNSET:
            field_dict["lang"] = lang
        if liked_by_author is not UNSET:
            field_dict["liked_by_author"] = liked_by_author
        if pinned is not UNSET:
            field_dict["pinned"] = pinned

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.comment_author import CommentAuthor  # noqa: PLC0415

        d = dict(src_dict)
        id = d.pop("id")

        video_id = d.pop("video_id")

        text = d.pop("text")

        created_at = datetime.datetime.fromisoformat(d.pop("created_at"))

        likes = d.pop("likes")

        replies = d.pop("replies")

        author = CommentAuthor.from_dict(d.pop("author"))

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        reply_to_id = d.pop("reply_to_id", UNSET)

        lang = d.pop("lang", UNSET)

        liked_by_author = d.pop("liked_by_author", UNSET)

        pinned = d.pop("pinned", UNSET)

        comment = cls(
            id=id,
            video_id=video_id,
            text=text,
            created_at=created_at,
            likes=likes,
            replies=replies,
            author=author,
            collected_at=collected_at,
            reply_to_id=reply_to_id,
            lang=lang,
            liked_by_author=liked_by_author,
            pinned=pinned,
        )

        comment.additional_properties = d
        return comment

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
