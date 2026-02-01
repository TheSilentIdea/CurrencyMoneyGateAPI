"""
Currency & Money Gate API v0.3 - Main Application
Flask application with /v1/normalize endpoint.

Deterministic. Stateless. No AI. No ML. No heuristics.
"""

from flask import Flask, request, jsonify, make_response
from typing import Any

from config import (
    VERSION,
    HEADER_VERSION,
    HEADER_PRIVACY,
    PRIVACY_POLICY_VALUE,
    VALID_INTENTS,
)
from currency_table import is_valid_currency
from core import normalize_amount
from serialization import build_response, build_error_response, generate_request_id


app = Flask(__name__)


def add_standard_headers(response):
    """Add standard headers to response."""
    response.headers[HEADER_VERSION] = VERSION
    response.headers[HEADER_PRIVACY] = PRIVACY_POLICY_VALUE
    return response


@app.route("/v1/normalize", methods=["POST"])
def normalize():
    """
    Normalize a monetary amount.
    
    Validates and normalizes monetary values into a canonical, unambiguous representation.
    Returns 200 for valid requests (even when pass=false).
    Returns 400 for malformed requests.
    """
    request_id = generate_request_id()
    
    # Parse JSON body
    try:
        body = request.get_json(force=True)
        if body is None:
            body = {}
    except Exception as e:
        response_body = build_error_response(
            errors=[("format_mismatch", f"Invalid JSON body: {str(e)}")],
            currency="",
            amount_intent="",
            request_id=request_id
        )
        response = make_response(jsonify(response_body), 400)
        return add_standard_headers(response)
    
    # Extract fields with defaults for error reporting
    amount = body.get("amount")
    currency = body.get("currency", "")
    amount_intent = body.get("amount_intent", "")
    format_hint = body.get("format")
    
    # Handle empty format object as absent
    if format_hint == {}:
        format_hint = None
    
    # Validate required fields (following ERROR_EVALUATION_ORDER)
    errors = []
    
    # 1. missing_amount
    if amount is None:
        errors.append(("missing_amount", "Field 'amount' is required."))
    elif not isinstance(amount, str):
        errors.append(("format_mismatch", f"Field 'amount' must be a string, got {type(amount).__name__}."))
    
    # 2. missing_currency
    if not currency:
        if "currency" not in body:
            errors.append(("missing_currency", "Field 'currency' is required."))
        elif currency == "":
            errors.append(("missing_currency", "Field 'currency' cannot be empty."))
    
    # 3. missing_amount_intent
    if not amount_intent:
        if "amount_intent" not in body:
            errors.append(("missing_amount_intent", "Field 'amount_intent' is required."))
        elif amount_intent == "":
            errors.append(("missing_amount_intent", "Field 'amount_intent' cannot be empty."))
    
    # 4. invalid_amount_intent (only if present but invalid)
    if amount_intent and amount_intent not in VALID_INTENTS:
        errors.append(("invalid_amount_intent", f"amount_intent must be one of: {sorted(VALID_INTENTS)}"))
    
    # 5. invalid_currency_case (only if present)
    if currency and isinstance(currency, str):
        if len(currency) != 3 or not currency.isascii() or not currency.isalpha():
            errors.append(("invalid_currency_case", "Currency code must be exactly 3 ASCII letters."))
        elif currency != currency.upper():
            errors.append(("invalid_currency_case", f"Currency code must be uppercase ISO 4217. Use '{currency.upper()}' not '{currency}'."))
    
    # 6. invalid_currency (only if format is correct but not in table)
    if currency and isinstance(currency, str) and len(currency) == 3 and currency.isascii() and currency.isalpha() and currency == currency.upper():
        if not is_valid_currency(currency):
            errors.append(("invalid_currency", f"Currency code '{currency}' not found in ISO 4217 table."))
    
    # Validate format fields if present
    if format_hint is not None:
        if not isinstance(format_hint, dict):
            errors.append(("format_mismatch", f"Field 'format' must be an object, got {type(format_hint).__name__}."))
        else:
            # Validate decimal_separator
            decimal_sep = format_hint.get("decimal_separator")
            if decimal_sep is not None and decimal_sep not in (".", ","):
                errors.append(("format_mismatch", f"format.decimal_separator must be '.' or ',', got '{decimal_sep}'."))
            
            # Validate thousand_separator
            thousand_sep = format_hint.get("thousand_separator")
            if thousand_sep is not None and thousand_sep not in (".", ",", " ", "'", "none"):
                errors.append(("format_mismatch", f"format.thousand_separator must be '.', ',', ' ', \"'\", or 'none', got '{thousand_sep}'."))
            
            # Validate grouping_size
            grouping_size = format_hint.get("grouping_size")
            if grouping_size is not None:
                if not isinstance(grouping_size, int) or grouping_size < 1 or grouping_size > 10:
                    errors.append(("format_mismatch", "format.grouping_size must be an integer between 1 and 10."))
            
            # Validate strict_grouping
            strict_grouping = format_hint.get("strict_grouping")
            if strict_grouping is not None and not isinstance(strict_grouping, bool):
                errors.append(("format_mismatch", "format.strict_grouping must be a boolean."))
    
    # If we have errors from request validation, return 400
    if errors:
        response_body = build_error_response(
            errors=errors,
            currency=currency if isinstance(currency, str) else "",
            amount_intent=amount_intent if isinstance(amount_intent, str) else "",
            request_id=request_id
        )
        response = make_response(jsonify(response_body), 400)
        return add_standard_headers(response)
    
    # All validation passed, proceed with normalization
    result = normalize_amount(
        amount=amount,
        currency=currency,
        amount_intent=amount_intent,
        format_hint=format_hint
    )
    
    response_body = build_response(
        result=result,
        currency=currency,
        amount_intent=amount_intent,
        request_id=request_id
    )
    
    # Always return 200 for valid requests, even when pass=false
    response = make_response(jsonify(response_body), 200)
    return add_standard_headers(response)


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "version": VERSION})


@app.route("/", methods=["GET"])
def root():
    """Root endpoint with API info."""
    return jsonify({
        "name": "Currency & Money Gate API",
        "version": VERSION,
        "description": "Validates and normalizes monetary values into canonical form.",
        "endpoint": "POST /v1/normalize"
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
