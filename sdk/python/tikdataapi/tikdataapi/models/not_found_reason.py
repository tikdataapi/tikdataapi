from enum import StrEnum


class NotFoundReason(StrEnum):
    BANNED = "banned"
    NONEXISTENT = "nonexistent"
    PRIVATE = "private"
    REMOVED = "removed"
    UNAVAILABLE = "unavailable"

    def __str__(self) -> str:
        return str(self.value)
