"""
Currency & Money Gate API v0.3 - Core Logic
All parsing, validation, and normalization logic.
Deterministic. No randomness. No locale dependence.
"""

import re
from decimal import Decimal, InvalidOperation, ROUND_DOWN
from dataclasses import dataclass, field

from config import (
    MAX_SAFE_INTEGER,
    MAX_COMPUTATION_DECIMALS,
    DEFAULT_GROUPING_SIZE,
    CURRENCY_SYMBOLS,
    ERROR_EVALUATION_ORDER,
)
from currency_table import get_currency_info, is_valid_currency


@dataclass
class NormalizationResult:
    """Result of normalization attempt."""
    success: bool
    normalized_amount: str | None = None
    minor_units: int | None = None
    precision: int | None = None
    flags: list[str] = field(default_factory=list)
    errors: list[tuple[str, str]] = field(default_factory=list)  # (code, message)
    
    def add_flag(self, flag: str) -> None:
        if flag not in self.flags:
            self.flags.append(flag)
    
    def add_error(self, code: str, message: str) -> None:
        self.errors.append((code, message))
    
    def sort_and_cap_flags(self, max_flags: int = 5) -> None:
        """Sort flags alphabetically and cap at max_flags."""
        self.flags = sorted(self.flags)[:max_flags]
    
    def sort_errors(self) -> None:
        """Sort errors according to deterministic evaluation order."""
        order_map = {code: i for i, code in enumerate(ERROR_EVALUATION_ORDER)}
        # Errors not in the order map go to the end, sorted alphabetically
        self.errors.sort(key=lambda e: (order_map.get(e[0], len(ERROR_EVALUATION_ORDER)), e[0]))


def normalize_amount(
    amount: str,
    currency: str,
    amount_intent: str,
    format_hint: dict | None = None
) -> NormalizationResult:
    """
    Normalize a monetary amount according to spec v0.3.
    
    Args:
        amount: Raw amount string
        currency: ISO 4217 currency code (must be uppercase)
        amount_intent: One of 'storage', 'computation', 'display'
        format_hint: Optional dict with decimal_separator, thousand_separator, 
                     grouping_size, strict_grouping
    
    Returns:
        NormalizationResult with success status and normalized values or errors
    """
    result = NormalizationResult(success=False)
    
    # Get currency info
    currency_info = get_currency_info(currency)
    if currency_info is None:
        result.add_error("invalid_currency", f"Currency code '{currency}' not found in ISO 4217 table.")
        return result
    
    minor_units_divisor, currency_decimals = currency_info
    
    # Add currency-specific flags
    if currency_decimals == 0:
        result.add_flag("zero_decimal_currency")
    elif currency_decimals == 3:
        result.add_flag("three_decimal_currency")
    
    # Parse format hints
    fmt = format_hint or {}
    explicit_decimal_sep = fmt.get("decimal_separator")
    explicit_thousand_sep = fmt.get("thousand_separator")
    grouping_size = fmt.get("grouping_size", DEFAULT_GROUPING_SIZE)
    strict_grouping = fmt.get("strict_grouping", False)
    
    # Step 1: Strip leading/trailing whitespace
    working = amount.strip()
    
    # Step 2: Check for empty amount
    if not working:
        result.add_error("empty_amount", "Amount string is empty or whitespace only.")
        return result
    
    # Step 3: Handle negative notation
    is_negative = False
    
    # Check for accounting notation (parentheses)
    if working.startswith("(") and working.endswith(")"):
        is_negative = True
        working = working[1:-1].strip()
        result.add_flag("accounting_negative_notation")
    # Check for leading minus
    elif working.startswith("-"):
        is_negative = True
        working = working[1:].strip()
    
    # Check for invalid negative formats
    if working.endswith("-"):
        result.add_error("invalid_negative_format", "Trailing minus sign is not accepted. Use leading minus or parentheses.")
        return result
    
    if working.startswith("-"):
        result.add_error("invalid_negative_format", "Double minus sign detected.")
        return result
    
    if working.startswith("(") or working.endswith(")"):
        result.add_error("invalid_negative_format", "Mismatched or nested parentheses in negative notation.")
        return result
    
    # Step 4: Strip currency symbols
    original_len = len(working)
    working = "".join(c for c in working if c not in CURRENCY_SYMBOLS)
    if len(working) < original_len:
        result.add_flag("currency_symbol_stripped")
    
    # Step 5: Strip currency code if present at start or end
    # Check for currency code (3 uppercase letters) at start or end
    currency_code_pattern = re.compile(r'^([A-Z]{3})\s*(.+)$|^(.+)\s*([A-Z]{3})$')
    match = currency_code_pattern.match(working)
    if match:
        if match.group(1):  # Currency code at start
            potential_code = match.group(1)
            if is_valid_currency(potential_code):
                working = match.group(2).strip()
                result.add_flag("currency_code_in_amount")
        elif match.group(4):  # Currency code at end
            potential_code = match.group(4)
            if is_valid_currency(potential_code):
                working = match.group(3).strip()
                result.add_flag("currency_code_in_amount")
    
    # Step 6: Check for invalid characters (letters after stripping symbols and codes)
    # Allow: digits, separators (. , space '), minus (should be stripped by now)
    invalid_chars = re.findall(r'[^\d.,\s\']', working)
    if invalid_chars:
        result.add_error("invalid_characters", f"Invalid characters found: {set(invalid_chars)}")
        return result
    
    # Step 7: Analyze separators
    has_dot = "." in working
    has_comma = "," in working
    has_space = " " in working
    has_apostrophe = "'" in working
    
    dot_count = working.count(".")
    comma_count = working.count(",")
    
    # Step 8: Determine decimal and thousand separators
    decimal_sep = None
    thousand_sep = None
    
    # Case: Both . and , present
    if has_dot and has_comma:
        if explicit_decimal_sep is None:
            result.add_error(
                "ambiguous_separators_require_format",
                "Both '.' and ',' present in amount. Provide format.decimal_separator to clarify."
            )
            return result
        decimal_sep = explicit_decimal_sep
        thousand_sep = "," if decimal_sep == "." else "."
    
    # Case: Only one separator type (. or ,)
    elif has_dot or has_comma:
        sep = "." if has_dot else ","
        sep_count = dot_count if has_dot else comma_count
        
        # Find position of last separator
        last_sep_pos = working.rfind(sep)
        digits_after = len(working) - last_sep_pos - 1
        
        if sep_count == 1:
            # Single separator - check if it's decimal or thousand
            if digits_after in (1, 2):
                # 1-2 digits after: treat as decimal
                decimal_sep = sep
            elif digits_after == 3:
                # Exactly 3 digits after: AMBIGUOUS
                if explicit_decimal_sep is not None:
                    decimal_sep = explicit_decimal_sep if explicit_decimal_sep == sep else None
                    if decimal_sep is None:
                        # Separator doesn't match declared decimal
                        thousand_sep = sep
                else:
                    result.add_error(
                        "ambiguous_separator_three_digits",
                        f"Single separator '{sep}' followed by exactly 3 digits is ambiguous. "
                        "Provide format.decimal_separator to clarify."
                    )
                    return result
            elif digits_after > 3:
                # More than 3 digits after: must be decimal (thousand separator would have max 3)
                decimal_sep = sep
            else:
                # 0 digits after: treat as thousand separator
                thousand_sep = sep
        else:
            # Multiple of the same separator: must be thousand separator
            thousand_sep = sep
    
    # Handle space and apostrophe as thousand separators
    if has_space and thousand_sep is None:
        thousand_sep = " "
    if has_apostrophe and thousand_sep is None:
        thousand_sep = "'"
    
    # Step 9: Extract numeric parts
    # Split by decimal separator if present
    if decimal_sep:
        parts = working.split(decimal_sep)
        if len(parts) > 2:
            result.add_error("multiple_decimal_separators", f"Multiple decimal separators '{decimal_sep}' found.")
            return result
        integer_part = parts[0]
        decimal_part = parts[1] if len(parts) > 1 else ""
    else:
        integer_part = working
        decimal_part = ""
    
    # Step 10: Clean integer part (remove thousand separators)
    thousand_separators_found = False
    if thousand_sep:
        if thousand_sep in integer_part:
            thousand_separators_found = True
            # Validate grouping if strict mode
            if strict_grouping:
                # Split by thousand separator and check grouping
                groups = integer_part.split(thousand_sep)
                # First group can be 1-grouping_size digits
                # All subsequent groups must be exactly grouping_size digits
                if len(groups) > 1:
                    for i, group in enumerate(groups):
                        if i == 0:
                            if not (1 <= len(group) <= grouping_size) or not group.isdigit():
                                result.add_error(
                                    "invalid_thousand_grouping",
                                    f"Invalid grouping: first group '{group}' must be 1-{grouping_size} digits."
                                )
                                return result
                        else:
                            if len(group) != grouping_size or not group.isdigit():
                                result.add_error(
                                    "invalid_thousand_grouping",
                                    f"Invalid grouping: group '{group}' must be exactly {grouping_size} digits."
                                )
                                return result
            else:
                result.add_flag("loose_grouping_accepted")
            
            integer_part = integer_part.replace(thousand_sep, "")
    
    if thousand_separators_found:
        result.add_flag("thousand_separator_detected")
    
    # Also clean any other potential thousand separators from integer part
    for sep in [" ", "'", ".", ","]:
        if sep != decimal_sep and sep in integer_part:
            integer_part = integer_part.replace(sep, "")
    
    # Step 11: Validate cleaned parts are digits
    if not integer_part:
        integer_part = "0"
    
    if not integer_part.isdigit():
        result.add_error("invalid_characters", f"Non-digit characters in integer part: '{integer_part}'")
        return result
    
    if decimal_part and not decimal_part.isdigit():
        result.add_error("invalid_characters", f"Non-digit characters in decimal part: '{decimal_part}'")
        return result
    
    # Step 12: Strip leading zeros (but keep at least one digit)
    original_integer = integer_part
    integer_part = integer_part.lstrip("0") or "0"
    if len(original_integer) > len(integer_part) and original_integer != "0":
        result.add_flag("leading_zeros_stripped")
    
    # Step 13: Build normalized amount
    input_precision = len(decimal_part)
    
    # Step 14: Validate precision based on intent
    if amount_intent == "storage":
        # Exact currency precision required
        if input_precision > currency_decimals:
            result.add_error(
                "precision_exceeds_currency",
                f"Precision {input_precision} exceeds {currency} maximum of {currency_decimals} decimals."
            )
            return result
        if input_precision < currency_decimals:
            result.add_error(
                "precision_below_currency",
                f"Precision {input_precision} is below {currency} required {currency_decimals} decimals. "
                f"For storage intent, exact precision is required."
            )
            return result
    
    elif amount_intent == "computation":
        # Allow up to MAX_COMPUTATION_DECIMALS
        if input_precision > MAX_COMPUTATION_DECIMALS:
            result.add_error(
                "precision_exceeds_computation_limit",
                f"Precision {input_precision} exceeds computation limit of {MAX_COMPUTATION_DECIMALS} decimals."
            )
            return result
    
    elif amount_intent == "display":
        # Allow less than or equal to currency precision
        if input_precision > currency_decimals:
            result.add_error(
                "precision_exceeds_currency",
                f"Precision {input_precision} exceeds {currency} maximum of {currency_decimals} decimals."
            )
            return result
    
    # Step 15: Build normalized_amount
    if amount_intent == "display":
        # Pad to currency decimals
        if input_precision < currency_decimals:
            decimal_part = decimal_part.ljust(currency_decimals, "0")
            result.add_flag("trailing_zeros_added")
        normalized_precision = currency_decimals
    elif amount_intent == "computation":
        # Preserve input precision
        normalized_precision = input_precision
    else:  # storage
        # Use currency precision (already validated to match)
        normalized_precision = currency_decimals
    
    # Build the normalized amount string
    if normalized_precision > 0:
        # Ensure decimal_part has correct length
        if len(decimal_part) < normalized_precision:
            decimal_part = decimal_part.ljust(normalized_precision, "0")
        normalized_amount = f"{integer_part}.{decimal_part[:normalized_precision]}"
    else:
        normalized_amount = integer_part
    
    # Step 16: Handle negative zero
    # Check if value is zero
    is_zero = (integer_part == "0" and (not decimal_part or decimal_part == "0" * len(decimal_part)))
    
    if is_negative and is_zero:
        if amount_intent == "computation":
            # Preserve negative zero
            normalized_amount = f"-{normalized_amount}"
        else:
            # Normalize to positive zero
            is_negative = False
            result.add_flag("negative_zero_normalized")
    elif is_negative:
        normalized_amount = f"-{normalized_amount}"
    
    # Step 17: Calculate minor_units
    try:
        # Use Decimal for precise calculation
        decimal_value = Decimal(normalized_amount.replace("-", ""))
        
        # For computation intent, truncate to currency precision
        if amount_intent == "computation" and input_precision > currency_decimals:
            # Truncate toward zero
            multiplier = Decimal(10 ** currency_decimals)
            minor_units_decimal = (decimal_value * multiplier).to_integral_value(rounding=ROUND_DOWN)
            result.add_flag("minor_units_truncated")
        else:
            minor_units_decimal = decimal_value * Decimal(minor_units_divisor)
        
        minor_units = int(minor_units_decimal)
        
        if is_negative:
            minor_units = -minor_units
        
    except (InvalidOperation, ValueError) as e:
        result.add_error("invalid_characters", f"Failed to parse amount: {e}")
        return result
    
    # Step 18: Check overflow
    if abs(minor_units) > MAX_SAFE_INTEGER:
        result.add_error(
            "overflow",
            f"Value exceeds safe integer range (2^53 - 1 = {MAX_SAFE_INTEGER})."
        )
        return result
    
    # Success!
    result.success = True
    result.normalized_amount = normalized_amount
    result.minor_units = minor_units
    result.precision = normalized_precision
    
    return result
