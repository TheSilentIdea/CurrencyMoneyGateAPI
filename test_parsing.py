"""
Currency & Money Gate API v0.3 - Parsing Tests
Tests for separator handling, symbol stripping, and format resolution.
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


class TestSpecExamples:
    """Tests from specification sections 10, 11, 12, 13."""
    
    def test_spec_section_10_storage_success(self):
        """Spec section 10: Success (storage intent)."""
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
        assert data["pass"] == True
        assert data["normalized_amount"] == "1234.56"
        assert data["minor_units"] == 123456
        assert data["currency"] == "EUR"
        assert data["precision"] == 2
        assert data["amount_intent"] == "storage"
        assert "currency_symbol_stripped" in data["flags"]
        assert "thousand_separator_detected" in data["flags"]
        assert data["errors"] == []
        assert data["version"] == "0.3.0"
    
    def test_spec_section_11_computation_truncation(self):
        """Spec section 11: Success (computation intent with truncation)."""
        response = post_json({
            "amount": "99.12345",
            "currency": "USD",
            "amount_intent": "computation"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "99.12345"
        assert data["minor_units"] == 9912  # Truncated, not 9913
        assert data["currency"] == "USD"
        assert data["precision"] == 5
        assert data["amount_intent"] == "computation"
        assert "minor_units_truncated" in data["flags"]
        assert data["errors"] == []
    
    def test_spec_section_12_ambiguous_three_digits(self):
        """Spec section 12: Failure (ambiguous three digits)."""
        response = post_json({
            "amount": "1,234",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["normalized_amount"] is None
        assert data["minor_units"] is None
        assert data["currency"] == "USD"
        assert data["precision"] is None
        assert data["amount_intent"] == "storage"
        assert len(data["errors"]) == 1
        assert data["errors"][0]["code"] == "ambiguous_separator_three_digits"
    
    def test_spec_section_13_invalid_currency_case(self):
        """Spec section 13: Failure (invalid currency case)."""
        response = post_json({
            "amount": "100.00",
            "currency": "usd",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "invalid_currency_case"


class TestAmbiguousSeparators:
    """Tests for separator ambiguity handling."""
    
    def test_comma_three_digits_ambiguous(self):
        """1,234 is ambiguous without format hint."""
        response = post_json({
            "amount": "1,234",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "ambiguous_separator_three_digits"
    
    def test_dot_three_digits_ambiguous(self):
        """1.234 is ambiguous without format hint."""
        response = post_json({
            "amount": "1.234",
            "currency": "EUR",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "ambiguous_separator_three_digits"
    
    def test_comma_three_digits_with_format_as_decimal(self):
        """1,234 with format hint as decimal = 1.234."""
        response = post_json({
            "amount": "1,234",
            "currency": "USD",
            "amount_intent": "computation",
            "format": {
                "decimal_separator": ","
            }
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "1.234"
        assert data["minor_units"] == 123  # Truncated from 1.234
    
    def test_comma_three_digits_with_format_as_thousand(self):
        """1,234 with format hint indicating comma is thousand sep = 1234."""
        response = post_json({
            "amount": "1,234",
            "currency": "USD",
            "amount_intent": "storage",
            "format": {
                "decimal_separator": "."
            }
        })
        
        # This should fail because 1234 doesn't have required decimals for storage
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "precision_below_currency"
    
    def test_both_separators_fail_without_format(self):
        """Both . and , present fails without format."""
        response = post_json({
            "amount": "1.234,56",
            "currency": "EUR",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "ambiguous_separators_require_format"
    
    def test_both_separators_with_format(self):
        """Both . and , present succeeds with format."""
        response = post_json({
            "amount": "1.234,56",
            "currency": "EUR",
            "amount_intent": "storage",
            "format": {
                "decimal_separator": ","
            }
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "1234.56"
    
    def test_single_separator_one_digit_unambiguous(self):
        """Single separator with 1 digit is unambiguous decimal."""
        response = post_json({
            "amount": "1234.5",
            "currency": "USD",
            "amount_intent": "display"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "1234.50"
    
    def test_single_separator_two_digits_unambiguous(self):
        """Single separator with 2 digits is unambiguous decimal."""
        response = post_json({
            "amount": "1234,56",
            "currency": "EUR",
            "amount_intent": "storage",
            "format": {
                "decimal_separator": ","
            }
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "1234.56"
    
    def test_multiple_same_separator_thousand(self):
        """Multiple of same separator = thousand separator."""
        response = post_json({
            "amount": "1,234,567",
            "currency": "JPY",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "1234567"
        assert data["minor_units"] == 1234567
        assert "thousand_separator_detected" in data["flags"]


class TestStrictGrouping:
    """Tests for strict grouping validation."""
    
    def test_strict_grouping_rejects_invalid(self):
        """strict_grouping=true rejects 1,23,567 with grouping_size=3."""
        response = post_json({
            "amount": "1,23,567",
            "currency": "JPY",
            "amount_intent": "storage",
            "format": {
                "strict_grouping": True,
                "grouping_size": 3
            }
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "invalid_thousand_grouping"
    
    def test_strict_grouping_accepts_valid(self):
        """strict_grouping=true accepts valid grouping."""
        response = post_json({
            "amount": "1,234,567",
            "currency": "JPY",
            "amount_intent": "storage",
            "format": {
                "strict_grouping": True,
                "grouping_size": 3
            }
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "1234567"
    
    def test_loose_grouping_flag(self):
        """loose_grouping_accepted flag when strict_grouping=false."""
        response = post_json({
            "amount": "1,23,567",
            "currency": "JPY",
            "amount_intent": "storage",
            "format": {
                "strict_grouping": False
            }
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert "loose_grouping_accepted" in data["flags"]
    
    def test_indian_grouping_size_2(self):
        """Indian numbering with grouping_size=2."""
        response = post_json({
            "amount": "12,34,567",
            "currency": "INR",
            "amount_intent": "storage",
            "format": {
                "strict_grouping": True,
                "grouping_size": 2,
                "decimal_separator": "."
            }
        })
        
        # This will fail because INR needs 2 decimals
        assert response.status_code == 200
        data = response.get_json()
        # Should fail on precision, not grouping
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "precision_below_currency"


class TestSymbolStripping:
    """Tests for currency symbol and code stripping."""
    
    def test_currency_symbol_stripped_flag(self):
        """currency_symbol_stripped flag is set."""
        response = post_json({
            "amount": "$100.00",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert "currency_symbol_stripped" in data["flags"]
        assert data["normalized_amount"] == "100.00"
    
    def test_euro_symbol_stripped(self):
        """Euro symbol stripped."""
        response = post_json({
            "amount": "€50.00",
            "currency": "EUR",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert "currency_symbol_stripped" in data["flags"]
    
    def test_currency_code_in_amount_flag(self):
        """currency_code_in_amount flag is set."""
        response = post_json({
            "amount": "USD 100.00",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert "currency_code_in_amount" in data["flags"]
    
    def test_invalid_characters_after_stripping(self):
        """invalid_characters triggers on letters after stripping."""
        response = post_json({
            "amount": "100abc.00",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "invalid_characters"


class TestNegativeFormats:
    """Tests for negative value handling."""
    
    def test_leading_minus_accepted(self):
        """Leading minus is accepted."""
        response = post_json({
            "amount": "-100.00",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "-100.00"
        assert data["minor_units"] == -10000
    
    def test_parentheses_accepted(self):
        """Accounting parentheses accepted."""
        response = post_json({
            "amount": "(100.00)",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "-100.00"
        assert "accounting_negative_notation" in data["flags"]
    
    def test_trailing_minus_rejected(self):
        """Trailing minus is rejected."""
        response = post_json({
            "amount": "100.00-",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "invalid_negative_format"
    
    def test_double_minus_rejected(self):
        """Double minus is rejected."""
        response = post_json({
            "amount": "--100.00",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "invalid_negative_format"
    
    def test_both_minus_and_parentheses_rejected(self):
        """Both minus and parentheses rejected."""
        response = post_json({
            "amount": "(-100.00)",
            "currency": "USD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "invalid_negative_format"


class TestZeroDecimalCurrencies:
    """Tests for currencies with no decimal places."""
    
    def test_jpy_no_decimals(self):
        """JPY accepts no decimals."""
        response = post_json({
            "amount": "1000",
            "currency": "JPY",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "1000"
        assert data["minor_units"] == 1000
        assert data["precision"] == 0
        assert "zero_decimal_currency" in data["flags"]
    
    def test_jpy_rejects_decimals(self):
        """JPY rejects decimal places."""
        response = post_json({
            "amount": "1000.50",
            "currency": "JPY",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "precision_exceeds_currency"


class TestThreeDecimalCurrencies:
    """Tests for currencies with 3 decimal places."""
    
    def test_kwd_three_decimals(self):
        """KWD accepts 3 decimals."""
        response = post_json({
            "amount": "100.123",
            "currency": "KWD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == True
        assert data["normalized_amount"] == "100.123"
        assert data["minor_units"] == 100123
        assert "three_decimal_currency" in data["flags"]
    
    def test_kwd_rejects_four_decimals(self):
        """KWD rejects 4 decimals."""
        response = post_json({
            "amount": "100.1234",
            "currency": "KWD",
            "amount_intent": "storage"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["pass"] == False
        assert data["errors"][0]["code"] == "precision_exceeds_currency"
