from enum import StrEnum


class VideoType(StrEnum):
    PHOTO = "photo"
    VIDEO = "video"

    def __str__(self) -> str:
        return str(self.value)
