from enum import StrEnum


class FeedbackCreatedDataStatus(StrEnum):
    NEW = "new"

    def __str__(self) -> str:
        return str(self.value)
