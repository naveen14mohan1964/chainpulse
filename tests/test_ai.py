"""
AI output validation and resilience tests across all 3 supply chain scenarios
"""
import sys
import os
import pytest
from unittest.mock import MagicMock, patch

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from ai.demand_ai import generate_demand_narrative
from ai.inventory_ai import generate_inventory_recommendations
from ai.supplier_ai import generate_supplier_narrative
from ai.gemini_client import generate, _generate_offline_fallback, get_client


def test_gemini_client_fallback_demand():
    text = _generate_offline_fallback("Analyze demand spike for SKU-0001 and SKU-0002")
    assert len(text) > 30
    assert "DEMAND" in text or "SKU" in text


def test_gemini_client_fallback_inventory():
    text = _generate_offline_fallback("Check inventory risk for SKU-0005")
    assert len(text) > 30
    assert "INVENTORY" in text or "SKU" in text


def test_gemini_client_fallback_supplier():
    text = _generate_offline_fallback("Evaluate supplier risk for SUP-001")
    assert len(text) > 30
    assert "SUPPLIER" in text or "SUP" in text


def test_gemini_client_fallback_generic():
    text = _generate_offline_fallback("General supply chain status query")
    assert len(text) > 30
    assert "INTELLIGENT SUPPLY CHAIN ANALYSIS" in text


def test_gemini_generate_offline_env():
    with patch.dict(os.environ, {"CHAINPULSE_OFFLINE_AI": "1"}):
        res = generate("Test prompt with SKU-0001")
        assert len(res) > 20


def test_gemini_generate_live_mocked():
    mock_genai_client = MagicMock()
    mock_response = MagicMock()
    mock_response.text = "Mocked Gemini 2.5 Flash Response for SKU-0001"
    mock_genai_client.models.generate_content.return_value = mock_response

    with patch("ai.gemini_client.get_client", return_value=mock_genai_client):
        with patch.dict(os.environ, {"CHAINPULSE_OFFLINE_AI": "0"}):
            res = generate("Generate demand forecast for SKU-0001")
            assert "Mocked Gemini 2.5 Flash Response" in res


def test_gemini_generate_retry_and_fallback():
    mock_genai_client = MagicMock()
    mock_genai_client.models.generate_content.side_effect = Exception("API rate limit exceeded")

    with patch("ai.gemini_client.get_client", return_value=mock_genai_client):
        with patch.dict(os.environ, {"CHAINPULSE_OFFLINE_AI": "0"}):
            res = generate("Generate demand forecast for SKU-0001", max_retries=1)
            assert len(res) > 20
            assert "DEMAND SPIKE ALERT" in res


def test_scenario_1_demand_narrative_structure():
    result = generate_demand_narrative()
    assert isinstance(result, dict)
    assert 'narrative' in result
    assert len(result['narrative']) > 30
    assert 'spike_count' in result
    assert isinstance(result['spike_count'], int)
    assert 'supporting_data' in result
    assert isinstance(result['supporting_data'], list)


def test_scenario_2_inventory_recommendations_structure():
    result = generate_inventory_recommendations()
    assert isinstance(result, dict)
    assert 'narrative' in result
    assert len(result['narrative']) > 30
    assert 'at_risk_count' in result
    assert isinstance(result['at_risk_count'], int)
    assert 'supporting_data' in result
    assert isinstance(result['supporting_data'], list)


def test_scenario_3_supplier_narrative_structure():
    result = generate_supplier_narrative()
    assert isinstance(result, dict)
    assert 'narrative' in result
    assert len(result['narrative']) > 30
    assert 'declining_count' in result
    assert isinstance(result['declining_count'], int)
    assert 'supporting_data' in result
    assert isinstance(result['supporting_data'], list)