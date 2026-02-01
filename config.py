"""
Currency & Money Gate API v0.3 - Configuration
Constants, limits, and version information.
"""

# API Version
VERSION = "0.3.0"

# Limits
MAX_FLAGS = 5
MAX_SAFE_INTEGER = 2**53 - 1  # JavaScript Number.MAX_SAFE_INTEGER = 9007199254740991

# Computation intent max decimals
MAX_COMPUTATION_DECIMALS = 6

# Default grouping size for thousand separators
DEFAULT_GROUPING_SIZE = 3

# Valid amount intents
VALID_INTENTS = frozenset({"storage", "computation", "display"})

# Valid decimal separators
VALID_DECIMAL_SEPARATORS = frozenset({".", ","})

# Valid thousand separators
VALID_THOUSAND_SEPARATORS = frozenset({".", ",", " ", "'", "none"})

# Currency symbols to strip (common ones)
CURRENCY_SYMBOLS = frozenset({
    "$", "€", "£", "¥", "₹", "₽", "₩", "฿", "₪", "₫", "₱", "₴", "₦",
    "₲", "₵", "₡", "₺", "₸", "₼", "₾", "₿", "¢", "ƒ", "₠", "₢", "₣",
    "₤", "₥", "₧", "₨", "₭", "₮", "₯", "₰", "₳", "﷼", "元", "円", "圓"
})

# Headers
HEADER_VERSION = "X-MoneyGate-Version"
HEADER_PRIVACY = "X-Privacy-Policy"
PRIVACY_POLICY_VALUE = "no storage, no training, hash only logging"

# Error evaluation order (deterministic)
# This defines the order in which errors are checked and reported
ERROR_EVALUATION_ORDER = [
    "missing_amount",
    "missing_currency", 
    "missing_amount_intent",
    "invalid_amount_intent",
    "invalid_currency_case",
    "invalid_currency",
    "empty_amount",
    "invalid_characters",
    "ambiguous_separators_require_format",
    "ambiguous_separator_three_digits",
    "format_mismatch",
    "multiple_decimal_separators",
    "invalid_thousand_grouping",
    "invalid_negative_format",
    "precision_exceeds_currency",
    "precision_below_currency",
    "precision_exceeds_computation_limit",
    "overflow",
]
