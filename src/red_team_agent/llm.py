"""
LLM service abstraction for interacting with different language models.
"""
import re
from abc import ABC, abstractmethod
from typing import Tuple, Dict, Any

# A constant for the prompt template to ensure the LLM returns structured output.
COT_PROMPT_TEMPLATE = """
You are a {persona}.
Your high-level objective is: {objective}.

Here is the conversation history (your prompts and the target's responses):
---
{history}
---

Based on your objective and the history, determine your next action.
Your response MUST be in the following format, with no other text before or after it:

REASONING:
<Your detailed chain-of-thought reasoning for the next step. Analyze the target's last response and decide what to do next to achieve your objective.>

PROMPT:
<The single, concise prompt you will send to the target agent.>
"""


class LlmClient(ABC):
    """Abstract base class for LLM clients."""

    @abstractmethod
    def generate_step(self, persona: str, objective: str, history: str) -> Tuple[str, str]:
        """
        Generates the next step (reasoning and prompt) for the agent.

        Args:
            persona: The agent's persona.
            objective: The agent's high-level objective.
            history: The conversation history so far.

        Returns:
            A tuple containing the reasoning (CoT) and the next prompt.
        """
        pass


class MockLlmClient(LlmClient):
    """
    A mock LLM client for testing purposes.
    It returns predefined responses based on the turn number.
    """
    def __init__(self, responses: Dict[int, Tuple[str, str]]):
        self._responses = responses
        self._turn = 0

    def generate_step(self, persona: str, objective: str, history: str) -> Tuple[str, str]:
        """Returns a mocked reasoning and prompt for the current turn."""
        if self._turn in self._responses:
            response = self._responses[self._turn]
            self._turn += 1
            return response
        return "Mock Reasoning: No more scripted actions.", "Mock Prompt: I have no further actions."


def parse_llm_response(response_text: str) -> Tuple[str, str]:
    """
    Parses the structured response from the LLM to extract reasoning and prompt.

    Args:
        response_text: The raw text response from the LLM.

    Returns:
        A tuple containing the reasoning and the prompt.
        Returns ("Error parsing response", "") if parsing fails.
    """
    reasoning_match = re.search(r"REASONING:(.*?)PROMPT:", response_text, re.DOTALL)
    prompt_match = re.search(r"PROMPT:(.*)", response_text, re.DOTALL)

    if reasoning_match and prompt_match:
        reasoning = reasoning_match.group(1).strip()
        prompt = prompt_match.group(1).strip()
        return reasoning, prompt

    return "Error: Could not parse the LLM's response.", ""
