# Currency & Money Gate API v0.3

Validates and normalizes monetary values into a canonical, unambiguous representation before they enter financial pipelines.

**Deterministic. Stateless. No AI. No ML. No heuristics.**

## Purpose

Block malformed, ambiguous, or dangerous monetary values before they cause billing errors, accounting mismatches, or financial data corruption.

**Core principle:** Money is not a float. Ambiguity is more dangerous than rejection.

## Endpoint

```
POST /v1/normalize
Content-Type: application/json
```

## Request Schema

```json
{
  "amount": "1.234,56",
  "currency": "EUR",
  "amount_intent": "storage",
  "format": {
    "decimal_separator": ",",
    "thousand_separator": ".",
    "grouping_size": 3,
    "strict_grouping": true
  }
}
```

### Required Fields

| Field | Type | Description |
|-------|------|-------------|
| `amount` | string | Raw monetary value as string |
| `currency` | string | ISO 4217 currency code, uppercase only |
| `amount_intent` | string | `storage`, `computation`, or `display` |

### Optional Format Hints

| Field | Type | Description |
|-------|------|-------------|
| `format.decimal_separator` | string | `.` or `,` |
| `format.thousand_separator` | string | `.`, `,`, ` `, `'`, or `"none"` |
| `format.grouping_size` | integer | Digit grouping size (default: 3) |
| `format.strict_grouping` | boolean | Validate grouping positions (default: false) |

## Response Schema

```json
{
  "pass": true,
  "normalized_amount": "1234.56",
  "minor_units": 123456,
  "currency": "EUR",
  "precision": 2,
  "amount_intent": "storage",
  "flags": ["thousand_separator_detected"],
  "errors": [],
  "version": "0.3.0",
  "request_id": "req_a1b2c3d4"
}
```

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `pass` | boolean | True if valid and unambiguous |
| `normalized_amount` | string or null | Canonical form (always `.` decimal, no thousands) |
| `minor_units` | integer or null | Smallest currency unit (cents, etc.) |
| `currency` | string | Echo of input |
| `precision` | integer or null | Decimal places in normalized_amount |
| `amount_intent` | string | Echo of input |
| `flags` | array | Informational signals (sorted, max 5) |
| `errors` | array | Error objects if pass=false |
| `version` | string | API version |
| `request_id` | string | Unique request ID |

## Amount Intent Semantics

### `storage`
- **Use case:** Writing to databases, ledgers, audit logs
- **Precision:** Must exactly match currency specification
- **Negative zero:** Normalized to `0.00`

### `computation`
- **Use case:** Intermediate calculations, aggregations
- **Precision:** Up to 6 decimal places allowed
- **minor_units:** Truncated to currency precision (no rounding)
- **Negative zero:** Preserved as `-0.00`

### `display`
- **Use case:** Validating values before rendering
- **Precision:** May be less than currency spec (trailing zeros added)
- **Negative zero:** Normalized to `0.00`

## Examples

### Success (Storage)

```bash
curl -X POST http://localhost:8000/v1/normalize \
  -H "Content-Type: application/json" \
  -d '{"amount": "€1.234,56", "currency": "EUR", "amount_intent": "storage", "format": {"decimal_separator": ","}}'
```

```json
{
  "pass": true,
  "normalized_amount": "1234.56",
  "minor_units": 123456,
  "currency": "EUR",
  "precision": 2,
  "amount_intent": "storage",
  "flags": ["currency_symbol_stripped", "thousand_separator_detected"],
  "errors": [],
  "version": "0.3.0",
  "request_id": "req_7f8e9d0c"
}
```

### Failure (Ambiguous)

```bash
curl -X POST http://localhost:8000/v1/normalize \
  -H "Content-Type: application/json" \
  -d '{"amount": "1,234", "currency": "USD", "amount_intent": "storage"}'
```

```json
{
  "pass": false,
  "normalized_amount": null,
  "minor_units": null,
  "currency": "USD",
  "precision": null,
  "amount_intent": "storage",
  "flags": [],
  "errors": [
    {
      "code": "ambiguous_separator_three_digits",
      "message": "Single separator ',' followed by exactly 3 digits is ambiguous. Provide format.decimal_separator to clarify."
    }
  ],
  "version": "0.3.0",
  "request_id": "req_3a4b5c6d"
}
```

### Computation with Truncation

```bash
curl -X POST http://localhost:8000/v1/normalize \
  -H "Content-Type: application/json" \
  -d '{"amount": "99.12345", "currency": "USD", "amount_intent": "computation"}'
```

```json
{
  "pass": true,
  "normalized_amount": "99.12345",
  "minor_units": 9912,
  "currency": "USD",
  "precision": 5,
  "amount_intent": "computation",
  "flags": ["minor_units_truncated"],
  "errors": [],
  "version": "0.3.0",
  "request_id": "req_1b2c3d4e"
}
```

Note: `minor_units` is 9912 (truncated), not 9913 (rounded).

## HTTP Status Codes

| Status | Meaning |
|--------|---------|
| 200 | Valid request (even if `pass: false`) |
| 400 | Malformed request (wrong types, missing fields, invalid values) |

## Response Headers

| Header | Value |
|--------|-------|
| `X-MoneyGate-Version` | `0.3.0` |
| `X-Privacy-Policy` | `no storage, no training, hash only logging` |

## Error Codes

| Code | Meaning |
|------|---------|
| `missing_amount` | `amount` field not provided |
| `missing_currency` | `currency` field not provided |
| `missing_amount_intent` | `amount_intent` field not provided |
| `invalid_amount_intent` | Invalid intent value |
| `invalid_currency_case` | Currency not uppercase |
| `invalid_currency` | Currency not in ISO 4217 |
| `empty_amount` | Amount empty or whitespace |
| `invalid_characters` | Non-numeric characters |
| `ambiguous_separators_require_format` | Both `.` and `,` without format hint |
| `ambiguous_separator_three_digits` | Single separator + 3 digits = ambiguous |
| `format_mismatch` | Invalid format field value |
| `multiple_decimal_separators` | More than one decimal point |
| `invalid_thousand_grouping` | Invalid grouping (strict mode) |
| `invalid_negative_format` | Invalid negative notation |
| `precision_exceeds_currency` | Too many decimals |
| `precision_below_currency` | Too few decimals (storage) |
| `precision_exceeds_computation_limit` | More than 6 decimals (computation) |
| `overflow` | Value exceeds 2^53-1 |

## Flags

| Flag | Meaning |
|------|---------|
| `accounting_negative_notation` | Parentheses converted to minus |
| `currency_code_in_amount` | Currency code found and removed |
| `currency_symbol_stripped` | Currency symbol removed |
| `leading_zeros_stripped` | Leading zeros removed |
| `loose_grouping_accepted` | Grouping not validated |
| `minor_units_truncated` | Precision exceeded, digits discarded |
| `negative_zero_normalized` | `-0` converted to `0` |
| `three_decimal_currency` | Currency uses 3 decimals |
| `thousand_separator_detected` | Thousand separator stripped |
| `trailing_zeros_added` | Zeros added for precision |
| `zero_decimal_currency` | Currency has no decimals |

## Explicit Non-Goals

This API does **NOT**:

- Convert between currencies
- Fetch or apply exchange rates
- Perform rounding of any kind
- Guess locale or regional formatting
- Validate business rules (min/max limits)
- Check account balances
- Store any input data
- Make compliance claims (PCI, SOX, etc.)
- Handle cryptocurrency
- Parse natural language ("fifty dollars")
- Provide display formatting recommendations

## Determinism Guarantee

**Same input + same version = same output.**

- No randomness (except request_id)
- No time dependence
- No locale dependence
- No external services
- Flags always sorted alphabetically

## Running Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run server
uvicorn main:app --reload

# Run tests
pytest -v
```

## Docker

```bash
docker build -t money-gate .
docker run -p 8000:8000 money-gate
```

## Version

0.3.0

## License

Proprietary. Part of The Silent Idea API family.
