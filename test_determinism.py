"""
Currency & Money Gate API v0.3 - Determinism Tests
Verifies that same request repeated 1000 times yields identical response except request_id.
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


def normalize_response(response_body: dict) -> dict:
    """Remove request_id for comparison."""
    result = response_body.copy()
    result.pop("request_id", None)
    return result


class TestDeterminism:
    """Test that responses are deterministic."""
    
    def test_determinism_simple_success(self):
        """Same request 1000 times yields identical response (except request_id)."""
        request_body = {
            "amount": "1234.56",
            "currency": "USD",
            "amount_intent": "storage"
        }
        
        # Get first response as baseline
        first_response = post_json(request_body)
        assert first_response.status_code == 200
        baseline = normalize_response(first_response.get_json())
        
        # Repeat 999 more times
        for i in range(999):
            response = post_json(request_body)
            assert response.status_code == 200
            current = normalize_response(response.get_json())
            assert current == baseline, f"Response differed on iteration {i+2}"
    
    def test_determinism_complex_success(self):
        """Complex request with format hints yields identical results."""
        request_body = {
            "amount": "€1.234,56",
            "currency": "EUR",
            "amount_intent": "storage",
            "format": {
                "decimal_separator": ","
            }
        }
        
        first_response = post_json(request_body)
        assert first_response.status_code == 200
        baseline = normalize_response(first_response.get_json())
        
        for i in range(999):
            response = post_json(request_body)
            assert response.status_code == 200
            current = normalize_response(response.get_json())
            assert current == baseline, f"Response differed on iteration {i+2}"
    
    def test_determinism_failure(self):
        """Failed requests are also deterministic."""
        request_body = {
            "amount": "1,234",
            "currency": "USD",
            "amount_intent": "storage"
        }
        
        first_response = post_json(request_body)
        assert first_response.status_code == 200
        assert first_response.get_json()["pass"] == False
        baseline = normalize_response(first_response.get_json())
        
        for i in range(999):
            response = post_json(request_body)
            current = normalize_response(response.get_json())
            assert current == baseline, f"Response differed on iteration {i+2}"
    
    def test_determinism_computation_truncation(self):
        """Computation intent with truncation is deterministic."""
        request_body = {
            "amount": "99.12345",
            "currency": "USD",
            "amount_intent": "computation"
        }
        
        first_response = post_json(request_body)
        assert first_response.status_code == 200
        baseline = normalize_response(first_response.get_json())
        
        # Verify truncation happened correctly
        assert baseline["pass"] == True
        assert baseline["minor_units"] == 9912  # Truncated, not 9913
        assert "minor_units_truncated" in baseline["flags"]
        
        for i in range(999):
            response = post_json(request_body)
            current = normalize_response(response.get_json())
            assert current == baseline, f"Response differed on iteration {i+2}"
    
    def test_determinism_flags_order(self):
        """Flags are always sorted alphabetically."""
        request_body = {
            "amount": "€1.234,56",
            "currency": "EUR",
            "amount_intent": "storage",
            "format": {
                "decimal_separator": ","
            }
        }
        
        for _ in range(100):
            response = post_json(request_body)
            flags = response.get_json()["flags"]
            assert flags == sorted(flags), "Flags should be sorted alphabetically"
    
    def test_determinism_errors_order(self):
        """Errors are always in deterministic order."""
        # Create a request that could generate multiple errors
        request_body = {
            "amount": "",
            "currency": "USD",
            "amount_intent": "storage"
        }
        
        first_response = post_json(request_body)
        baseline = normalize_response(first_response.get_json())
        
        for _ in range(100):
            response = post_json(request_body)
            current = normalize_response(response.get_json())
            assert current["errors"] == baseline["errors"], "Errors should be in consistent order"
    
    def test_version_always_present(self):
        """Version is always present in response body and headers."""
        test_cases = [
            {"amount": "100.00", "currency": "USD", "amount_intent": "storage"},
            {"amount": "invalid", "currency": "USD", "amount_intent": "storage"},
            {"currency": "USD", "amount_intent": "storage"},  # Missing amount
        ]
        
        for request_body in test_cases:
            response = post_json(request_body)
            assert "version" in response.get_json()
            assert response.get_json()["version"] == "0.3.0"
            assert "X-MoneyGate-Version" in response.headers
            assert response.headers["X-MoneyGate-Version"] == "0.3.0"
