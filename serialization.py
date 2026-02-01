"""
Currency & Money Gate API v0.3 - Serialization
Output shaping to ensure all fields are always present.
"""

import uuid
from typing import Any

from config import VERSION, MAX_FLAGS
from core import NormalizationResult


def generate_request_id() -> str:
    """Generate a unique request ID using UUID v4."""
    return f"req_{uuid.uuid4().hex[:12]}"


def build_response(
    result: NormalizationResult,
    currency: str,
    amount_intent: str,
    request_id: str | None = None
) -> dict[str, Any]:
    """
    Build the response dictionary from a NormalizationResult.
    Ensures all fields are always present.
    
    Args:
        result: The normalization result
        currency: The currency code from the request
        amount_intent: The amount intent from the request
        request_id: Optional request ID (generated if not provided)
    
    Returns:
        Dictionary ready for JSON serialization
    """
    # Sort and cap flags
    result.sort_and_cap_flags(MAX_FLAGS)
    
    # Sort errors deterministically
    result.sort_errors()
    
    # Build error details
    errors = [
        {"code": code, "message": message}
        for code, message in result.errors
    ]
    
    return {
        "pass": result.success,
        "normalized_amount": result.normalized_amount if result.success else None,
        "minor_units": result.minor_units if result.success else None,
        "currency": currency,
        "precision": result.precision if result.success else None,
        "amount_intent": amount_intent,
        "flags": result.flags,
        "errors": errors,
        "version": VERSION,
        "request_id": request_id or generate_request_id(),
    }


def build_error_response(
    errors: list[tuple[str, str]],
    currency: str,
    amount_intent: str,
    request_id: str | None = None,
    flags: list[str] | None = None
) -> dict[str, Any]:
    """
    Build an error response without going through full normalization.
    Used for early validation failures.
    
    Args:
        errors: List of (code, message) tuples
        currency: The currency code from the request (or echo of invalid input)
        amount_intent: The amount intent from the request (or echo of invalid input)
        request_id: Optional request ID (generated if not provided)
        flags: Optional list of flags
    
    Returns:
        Dictionary ready for JSON serialization
    """
    # Sort errors deterministically
    from config import ERROR_EVALUATION_ORDER
    order_map = {code: i for i, code in enumerate(ERROR_EVALUATION_ORDER)}
    sorted_errors = sorted(errors, key=lambda e: (order_map.get(e[0], len(ERROR_EVALUATION_ORDER)), e[0]))
    
    error_details = [
        {"code": code, "message": message}
        for code, message in sorted_errors
    ]
    
    # Sort and cap flags
    sorted_flags = sorted(flags or [])[:MAX_FLAGS]
    
    return {
        "pass": False,
        "normalized_amount": None,
        "minor_units": None,
        "currency": currency,
        "precision": None,
        "amount_intent": amount_intent,
        "flags": sorted_flags,
        "errors": error_details,
        "version": VERSION,
        "request_id": request_id or generate_request_id(),
    }
