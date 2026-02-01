"""
Currency & Money Gate API v0.3 - Models
Request and response models (documentation purposes).
No Pydantic dependency - validation is done manually in main.py.
"""

from dataclasses import dataclass
from typing import Literal

from config import VALID_INTENTS, VALID_DECIMAL_SEPARATORS, VALID_THOUSAND_SEPARATORS


# These are documentation classes showing the expected structure.
# Actual validation is performed manually in main.py.

@dataclass
class FormatHint:
    """Optional formatting hints to resolve ambiguity."""
    decimal_separator: str | None = None
    thousand_separator: str | None = None
    grouping_size: int = 3
    strict_grouping: bool = False


@dataclass
class NormalizeRequest:
    """Request model for the /v1/normalize endpoint."""
    amount: str
    currency: str
    amount_intent: str
    format: FormatHint | None = None


@dataclass
class ErrorDetail:
    """Error detail with code and message."""
    code: str
    message: str


@dataclass
class NormalizeResponse:
    """Response model for the /v1/normalize endpoint."""
    pass_: bool  # 'pass' in JSON
    normalized_amount: str | None
    minor_units: int | None
    currency: str
    precision: int | None
    amount_intent: str
    flags: list[str]
    errors: list[ErrorDetail]
    version: str
    request_id: str
