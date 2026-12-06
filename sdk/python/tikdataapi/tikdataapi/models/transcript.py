from __future__ import annotations

import datetime
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar, cast

from attrs import define as _attrs_define
from attrs import field as _attrs_field

if TYPE_CHECKING:
    from ..models.transcript_segment import TranscriptSegment


T = TypeVar("T", bound="Transcript")


@_attrs_define
class Transcript:
    """The transcript of a video, from the subtitles of TikTok. Most are made by its speech recognition
    (`source` `ASR`); they can have errors.

        Attributes:
            video_id (str):  Example: 7708543740230536461.
            language (str): The language of this transcript, as TikTok names it. Example: eng-US.
            source (str): Where the subtitles come from, as TikTok names it: `ASR` is speech recognition. Example: ASR.
            languages (list[str]): Every language that the video has subtitles in. Pick one with `lang`. Example: ['eng-US',
                'deu-DE'].
            segments (list[TranscriptSegment]):
            text (str): The text of the segments Example: hello everyone welcome back.
            collected_at (datetime.datetime): When we read this transcript from TikTok. A transcript from cache keeps the
                time of its own read. Example: 2026-12-03T19:45:00Z.
    """

    video_id: str
    language: str
    source: str
    languages: list[str]
    segments: list[TranscriptSegment]
    text: str
    collected_at: datetime.datetime
    additional_properties: dict[str, Any] = _attrs_field(init=False, factory=dict)

    def to_dict(self) -> dict[str, Any]:
        video_id = self.video_id

        language = self.language

        source = self.source

        languages = self.languages

        segments = []
        for segments_item_data in self.segments:
            segments_item = segments_item_data.to_dict()
            segments.append(segments_item)

        text = self.text

        collected_at = self.collected_at.isoformat()

        field_dict: dict[str, Any] = {}
        field_dict.update(self.additional_properties)
        field_dict.update(
            {
                "video_id": video_id,
                "language": language,
                "source": source,
                "languages": languages,
                "segments": segments,
                "text": text,
                "collected_at": collected_at,
            }
        )

        return field_dict

    @classmethod
    def from_dict(cls: type[T], src_dict: Mapping[str, Any]) -> T:
        from ..models.transcript_segment import TranscriptSegment  # noqa: PLC0415

        d = dict(src_dict)
        video_id = d.pop("video_id")

        language = d.pop("language")

        source = d.pop("source")

        languages = cast(list[str], d.pop("languages"))

        segments = []
        _segments = d.pop("segments")
        for segments_item_data in _segments:
            segments_item = TranscriptSegment.from_dict(segments_item_data)

            segments.append(segments_item)

        text = d.pop("text")

        collected_at = datetime.datetime.fromisoformat(d.pop("collected_at"))

        transcript = cls(
            video_id=video_id,
            language=language,
            source=source,
            languages=languages,
            segments=segments,
            text=text,
            collected_at=collected_at,
        )

        transcript.additional_properties = d
        return transcript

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
