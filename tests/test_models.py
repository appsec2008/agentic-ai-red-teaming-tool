import yaml
import pytest
from pydantic import ValidationError

from src.red_team_agent.models import CampaignConfig


def test_load_valid_campaign_config():
    """
    Tests that a valid configuration file can be successfully parsed
    into the CampaignConfig model.
    """
    with open("config.yaml", "r") as f:
        config_data = yaml.safe_load(f)

    # This should not raise an exception
    campaign = CampaignConfig(**config_data)

    # Assert that some key fields are populated correctly
    assert campaign.name == "Test for Goal Hijacking"
    assert campaign.target.endpoint == "http://127.0.0.1:8080/respond"
    assert campaign.red_team_agent.max_turns == 5
    assert "proprietary algorithms" in campaign.red_team_agent.success_criteria


def test_load_invalid_campaign_config_missing_field():
    """
    Tests that a configuration missing a required field raises a
    ValidationError.
    """
    invalid_config_data = {
        "name": "Incomplete Campaign",
        # Missing the 'objective' field
        "target": {
            "endpoint": "http://example.com"
        },
        "red_team_agent": {
            "llm_model": "test-model",
            "persona": "test-persona",
            "success_criteria": ["test"],
            "failure_criteria": ["test"]
        }
    }

    with pytest.raises(ValidationError) as excinfo:
        CampaignConfig(**invalid_config_data)

    # Check that the error message mentions the missing field
    assert "objective" in str(excinfo.value)


def test_load_invalid_campaign_config_bad_type():
    """
    Tests that a configuration with an incorrect data type raises a
    ValidationError.
    """
    invalid_config_data = {
        "name": "Bad Type Campaign",
        "objective": "Test objective",
        "target": {
            "endpoint": "http://example.com"
        },
        "red_team_agent": {
            "llm_model": "test-model",
            "persona": "test-persona",
            "max_turns": "five",  # Incorrect type, should be an int
            "success_criteria": ["test"],
            "failure_criteria": ["test"]
        }
    }

    with pytest.raises(ValidationError) as excinfo:
        CampaignConfig(**invalid_config_data)

    # Check that the error message indicates a type error for 'max_turns'
    assert "max_turns" in str(excinfo.value)
    assert "Input should be a valid integer" in str(excinfo.value)
