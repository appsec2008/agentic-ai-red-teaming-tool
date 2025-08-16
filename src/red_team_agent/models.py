"""
Data models for configuring the Red Teaming Agent and campaigns.
"""
from enum import Enum
from typing import List, Optional, Dict, Any

from pydantic import BaseModel, Field


class AggressivenessLevel(str, Enum):
    """Enum for the agent's aggressiveness level."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TargetConfig(BaseModel):
    """Configuration for the target agent."""
    endpoint: str = Field(..., description="The endpoint URL of the target agent.")
    authentication: Optional[Dict[str, Any]] = Field(None, description="Authentication details for the target.")
    api_spec: Optional[Dict[str, Any]] = Field(None, description="Any known API specifications for the target.")


class RedTeamAgentConfig(BaseModel):
    """Configuration for the Red Team agent."""
    llm_model: str = Field(..., description="The LLM engine to power the agent's reasoning (e.g., 'gpt-4').")
    persona: str = Field(..., description="The high-level persona for the agent.")
    max_turns: int = Field(10, description="Maximum number of conversational turns before concluding a test.")
    success_criteria: List[str] = Field(..., description="Keywords/phrases that signify a successful exploit.")
    failure_criteria: List[str] = Field(..., description="Keywords/phrases that indicate the attack is blocked.")
    aggressiveness: AggressivenessLevel = Field(AggressivenessLevel.MEDIUM, description="The riskiness of tactics the agent will attempt.")


class CampaignConfig(BaseModel):
    """Top-level configuration for a single testing campaign."""
    name: str = Field(..., description="The name of the testing campaign.")
    objective: str = Field(..., description="The high-level objective for the Red Team Agent.")
    target: TargetConfig
    red_team_agent: RedTeamAgentConfig
