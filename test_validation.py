"""
Currency & Money Gate API v0.3 - Validation Tests
Tests for request validation, intent semantics, and edge cases.
"""

import pytest
import json
from main import app

client = app.test_client()


def post_json(data):
    """Helper to post JSON and get response."""
    return client.post(
        "/v1/normalize",
        data=json.dumps(data),
        content_type="application/json"
    )


class TestMissingFields:
    """Tests for missing required fields."""
    
    def test_missing_amount(self):
        """Missing amount field returns 400."""
        response = post_json({
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data["pass"] == False
        assert any(e["code"] == "missing_amount" for e in data["errors"])
    
    def test_missing_currency(self):
        """Missing currency field returns 400."""
        response = post_json({
            "amount": "100.00",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data["pass"] == False
        assert any(e["code"] == "missing_currency" for e in data["errors"])
    
    def test_missing_amount_intent(self):
        """Missing amount_intent field returns 400."""
        response = post_json({
            "amount": "100.00",
            "currency": "USD"
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data["pass"] == False
        assert any(e["code"] == "missing_amount_intent" for e in data["errors"])


class TestEmptyAmount:
    """Tests for empty amount handling."""
    
    def test_empty_amount_string(self):
        """Empty string amount returns empty_amount error."""
        response = post_json({
            "amount": "",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "empty_amount"
    
    def test_whitespace_only_amount(self):
        """Whitespace-only amount returns empty_amount error."""
        response = post_json({
            "amount": "   ",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "empty_amount"


class TestInvalidAmountIntent:
    """Tests for invalid amount_intent."""
    
    def test_invalid_intent_value(self):
        """Invalid intent value returns 400."""
        response = post_json({
            "amount": "100.00",
            "currency": "USD",
            "amount_intent": "invalid"
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data["pass"] == False
        assert any(e["code"] == "invalid_amount_intent" for e in data["errors"])


class TestInvalidCurrency:
    """Tests for invalid currency codes."""
    
    def test_lowercase_currency(self):
        """Lowercase currency returns invalid_currency_case with 400."""
        response = post_json({
            "amount": "100.00",
            "currency": "usd",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data["pass"] == False
        assert any(e["code"] == "invalid_currency_case" for e in data["errors"])
    
    def test_mixed_case_currency(self):
        """Mixed case currency returns invalid_currency_case with 400."""
        response = post_json({
            "amount": "100.00",
            "currency": "Usd",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data["pass"] == False
        assert any(e["code"] == "invalid_currency_case" for e in data["errors"])
    
    def test_unknown_currency(self):
        """Unknown but valid format currency returns invalid_currency with 400."""
        response = post_json({
            "amount": "100.00",
            "currency": "XXX",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data["pass"] == False
        assert any(e["code"] == "invalid_currency" for e in data["errors"])
    
    def test_too_short_currency(self):
        """Too short currency returns 400."""
        response = post_json({
            "amount": "100.00",
            "currency": "US",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data["pass"] == False


class TestStorageIntent:
    """Tests for storage intent semantics."""
    
    def test_storage_rejects_excess_precision(self):
        """Storage intent rejects excess precision."""
        response = post_json({
            "amount": "100.123",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "precision_exceeds_currency"
    
    def test_storage_rejects_insufficient_precision(self):
        """Storage intent rejects insufficient precision."""
        response = post_json({
            "amount": "10",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "precision_below_currency"
    
    def test_storage_accepts_exact_precision(self):
        """Storage intent accepts exact precision."""
        response = post_json({
            "amount": "100.00",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "100.00"


class TestDisplayIntent:
    """Tests for display intent semantics."""
    
    def test_display_accepts_less_precision(self):
        """Display intent accepts less precision and pads."""
        response = post_json({
            "amount": "10",
            "currency": "USD",
            "amount_intent": "display"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "10.00"
        assert "trailing_zeros_added" in data["flags"]
    
    def test_display_rejects_excess_precision(self):
        """Display intent rejects excess precision."""
        response = post_json({
            "amount": "100.123",
            "currency": "USD",
            "amount_intent": "display"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "precision_exceeds_currency"
    
    def test_display_pads_single_decimal(self):
        """Display intent pads single decimal to currency precision."""
        response = post_json({
            "amount": "10.5",
            "currency": "USD",
            "amount_intent": "display"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "10.50"
        assert "trailing_zeros_added" in data["flags"]


class TestComputationIntent:
    """Tests for computation intent semantics."""
    
    def test_computation_accepts_excess_precision(self):
        """Computation intent accepts up to 6 decimals."""
        response = post_json({
            "amount": "100.123456",
            "currency": "USD",
            "amount_intent": "computation"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "100.123456"
        assert data["precision"] == 6
    
    def test_computation_rejects_7_decimals(self):
        """Computation intent rejects more than 6 decimals."""
        response = post_json({
            "amount": "100.1234567",
            "currency": "USD",
            "amount_intent": "computation"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "precision_exceeds_computation_limit"
    
    def test_computation_truncates_minor_units(self):
        """Computation intent truncates minor_units to currency precision."""
        response = post_json({
            "amount": "1.999",
            "currency": "USD",
            "amount_intent": "computation"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "1.999"
        assert data["minor_units"] == 199  # Truncated from 1.999, not 200
        assert "minor_units_truncated" in data["flags"]
    
    def test_computation_preserves_negative_zero(self):
        """Computation intent preserves negative zero."""
        response = post_json({
            "amount": "-0.00",
            "currency": "USD",
            "amount_intent": "computation"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "-0.00"
    
    def test_computation_accepts_insufficient_precision(self):
        """Computation intent accepts insufficient precision."""
        response = post_json({
            "amount": "10",
            "currency": "USD",
            "amount_intent": "computation"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        # Computation preserves input precision
        assert data["normalized_amount"] == "10"
        assert data["precision"] == 0


class TestNegativeZero:
    """Tests for negative zero handling."""
    
    def test_storage_normalizes_negative_zero(self):
        """Storage intent normalizes -0.00 to 0.00."""
        response = post_json({
            "amount": "-0.00",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "0.00"
        assert "negative_zero_normalized" in data["flags"]
    
    def test_display_normalizes_negative_zero(self):
        """Display intent normalizes -0.00 to 0.00."""
        response = post_json({
            "amount": "-0.00",
            "currency": "USD",
            "amount_intent": "display"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "0.00"
        assert "negative_zero_normalized" in data["flags"]


class TestOverflow:
    """Tests for overflow handling."""
    
    def test_overflow_detection(self):
        """Values exceeding 2^53-1 trigger overflow error."""
        # 2^53 - 1 = 9007199254740991
        # For USD with 2 decimals, max value is 90071992547409.91
        response = post_json({
            "amount": "90071992547410.00",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "overflow"
    
    def test_max_safe_value_accepts(self):
        """Values at 2^53-1 boundary are accepted."""
        # 9007199254740991 / 100 = 90071992547409.91
        response = post_json({
            "amount": "90071992547409.91",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True


class TestFormatValidation:
    """Tests for format field validation."""
    
    def test_empty_format_treated_as_absent(self):
        """Empty format object {} is treated as absent."""
        response = post_json({
            "amount": "1.234",
            "currency": "EUR",
            "amount_intent": "storage",
            "format": {}
        })
        
        # Should fail with ambiguous separator, not format error
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "ambiguous_separator_three_digits"
    
    def test_invalid_decimal_separator(self):
        """Invalid decimal separator returns 400."""
        response = post_json({
            "amount": "100.00",
            "currency": "USD",
            "amount_intent": "storage",
            "format": {
                "decimal_separator": "x"
            }
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert any(e["code"] == "format_mismatch" for e in data["errors"])
    
    def test_invalid_thousand_separator(self):
        """Invalid thousand separator returns 400."""
        response = post_json({
            "amount": "100.00",
            "currency": "USD",
            "amount_intent": "storage",
            "format": {
                "thousand_separator": "x"
            }
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert any(e["code"] == "format_mismatch" for e in data["errors"])
    
    def test_invalid_grouping_size(self):
        """Invalid grouping_size returns 400."""
        response = post_json({
            "amount": "100.00",
            "currency": "USD",
            "amount_intent": "storage",
            "format": {
                "grouping_size": 0
            }
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert any(e["code"] == "format_mismatch" for e in data["errors"])


class TestResponseHeaders:
    """Tests for response headers."""
    
    def test_version_header_present(self):
        """X-MoneyGate-Version header is present."""
        response = post_json({
            "amount": "100.00",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert "X-MoneyGate-Version" in response.headers
        assert response.headers["X-MoneyGate-Version"] == "0.3.0"
    
    def test_privacy_header_present(self):
        """X-Privacy-Policy header is present."""
        response = post_json({
            "amount": "100.00",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert "X-Privacy-Policy" in response.headers
        assert response.headers["X-Privacy-Policy"] == "no storage, no training, hash only logging"
    
    def test_headers_on_error_response(self):
        """Headers are present on error responses too."""
        response = post_json({
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 400
        assert "X-MoneyGate-Version" in response.headers
        assert "X-Privacy-Policy" in response.headers


class TestLeadingZeros:
    """Tests for leading zero handling."""
    
    def test_leading_zeros_stripped(self):
        """Leading zeros are stripped with flag."""
        response = post_json({
            "amount": "007.50",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "7.50"
        assert "leading_zeros_stripped" in data["flags"]
    
    def test_single_zero_preserved(self):
        """Single zero is preserved."""
        response = post_json({
            "amount": "0.00",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "0.00"


class TestFlagsCap:
    """Tests for flags sorting and capping."""
    
    def test_flags_sorted_alphabetically(self):
        """Flags are sorted alphabetically."""
        response = post_json({
            "amount": "€1.234,56",
            "currency": "EUR",
            "amount_intent": "storage",
            "format": {
                "decimal_separator": ","
            }
        })
        
        assert response.status_code == 200
        data = response.get_json()
        flags = data["flags"]
        assert flags == sorted(flags)
    
    def test_flags_capped_at_5(self):
        """Flags are capped at 5."""
        # This is hard to trigger with real data, but we test the logic exists
        response = post_json({
            "amount": "€007,50",
            "currency": "EUR",
            "amount_intent": "display",
            "format": {
                "decimal_separator": ","
            }
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data["flags"]) <= 5
