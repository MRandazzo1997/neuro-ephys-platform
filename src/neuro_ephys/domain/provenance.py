import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from types import MappingProxyType


def _freeze_parameters(parameters: Mapping[str, object]) -> Mapping[str, object]:
    return MappingProxyType(
        {
            key: _freeze_parameters(value) if isinstance(value, Mapping) else value
            for key, value in parameters.items()
        }
    )


@dataclass(frozen=True)
class Provenance:
    """Record the input and settings used for a spike sorting run."""

    input_sha256: str
    sorter_name: str
    sorter_version: str
    parameters: Mapping[str, object]
    created_at: datetime

    def __post_init__(self) -> None:
        if not isinstance(self.input_sha256, str) or not re.fullmatch(
            r"[0-9a-f]{64}", self.input_sha256
        ):
            raise ValueError(
                "input_sha256 must be a str and a valid SHA256 hash in lowercase hexadecimal"
            )

        for field_name in ("sorter_name", "sorter_version"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value:
                raise ValueError(f"{field_name} must be a non-empty string")

        if (
            not isinstance(self.created_at, datetime)
            or self.created_at.utcoffset() is None
        ):
            raise ValueError("created_at must be a timezone-aware datetime")

        object.__setattr__(self, "parameters", _freeze_parameters(self.parameters))
