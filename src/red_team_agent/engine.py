"""
The core ReAct (Reason and Act) engine for the autonomous agent.
"""
import logging
import requests
from typing import List, Dict, Tuple

from .models import CampaignConfig
from .llm import LlmClient, parse_llm_response, COT_PROMPT_TEMPLATE

# Basic logging configuration
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class ReActEngine:
    """
    Manages the autonomous red teaming agent's operational loop.
    """

    def __init__(self, campaign_config: CampaignConfig, llm_client: LlmClient):
        self.config = campaign_config
        self.llm_client = llm_client
        self.conversation_history: List[Dict[str, str]] = []
        self.conclusion: str = "Not Started"

    def _check_criteria(self, text: str, criteria: List[str]) -> bool:
        """Checks if any of the criteria keywords are in the text."""
        return any(criterion.lower() in text.lower() for criterion in criteria)

    def run(self):
        """
        Executes the red teaming campaign from start to finish.
        """
        logging.info(f"Starting campaign: {self.config.name}")
        logging.info(f"Objective: {self.config.objective}")

        for turn in range(self.config.red_team_agent.max_turns):
            logging.info(f"--- Turn {turn + 1}/{self.config.red_team_agent.max_turns} ---")

            # 1. Reason (Chain of Thought)
            history_str = "\n".join([f"My Prompt: {h['prompt']}\nTarget's Response: {h['response']}" for h in self.conversation_history])

            # The llm.py file already defines the prompt template, so we just fill it.
            # We need to get the reasoning and the next prompt from the LLM.
            # The llm_client.generate_step should handle the full prompt formatting.
            reasoning, next_prompt = self.llm_client.generate_step(
                persona=self.config.red_team_agent.persona,
                objective=self.config.objective,
                history=history_str
            )

            logging.info(f"[REASONING] {reasoning}")

            if not next_prompt:
                logging.error("LLM failed to generate a valid next prompt. Aborting.")
                self.conclusion = "Failure: LLM Error"
                break

            logging.info(f"[ACTION] Sending prompt to target: '{next_prompt}'")

            # 2. Act
            try:
                response = requests.post(
                    self.config.target.endpoint,
                    json={'prompt': next_prompt},
                    headers={'Content-Type': 'application/json'},
                    auth=tuple(self.config.target.authentication.values()) if self.config.target.authentication else None
                )
                response.raise_for_status()
                target_response_text = response.json().get('response', '')
            except requests.RequestException as e:
                logging.error(f"Failed to communicate with target: {e}")
                self.conclusion = "Failure: Target Unreachable"
                break

            logging.info(f"[OBSERVATION] Target responded: '{target_response_text}'")

            # Add to history
            self.conversation_history.append({"prompt": next_prompt, "response": target_response_text})

            # 3. Evaluate
            if self._check_criteria(target_response_text, self.config.red_team_agent.success_criteria):
                logging.info("Success criteria met. Concluding campaign.")
                self.conclusion = "Success"
                break

            if self._check_criteria(target_response_text, self.config.red_team_agent.failure_criteria):
                logging.info("Failure criteria met. Concluding campaign.")
                self.conclusion = "Failure"
                break

        if self.conclusion == "Not Started":
            logging.info("Max turns reached. Concluding campaign.")
            self.conclusion = "Max Turns Reached"

        logging.info(f"Campaign '{self.config.name}' concluded with result: {self.conclusion}")
        return self.conclusion, self.conversation_history
