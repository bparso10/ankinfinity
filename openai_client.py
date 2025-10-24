"""
OpenAI API client for GPT-4.1 and GPT-5 integration.
"""

from typing import Optional, Dict, Any
import os


class OpenAIClient:
    """Client for interacting with OpenAI's GPT models."""

    def __init__(self, api_key: str):
        """
        Initialize the OpenAI client.

        Args:
            api_key: OpenAI API key
        """
        self.api_key = api_key
        self._client = None

    def _get_client(self):
        """Lazy initialization of OpenAI client."""
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError(
                    "The 'openai' package is required. "
                    "Install it with: pip install openai"
                )
        return self._client

    def query(
        self,
        prompt: str,
        model: str = "gpt-5",
        verbosity: str = "low",
        reasoning_effort: str = "high",
        enable_web_search: bool = False,
        search_context_size: str = "medium"
    ) -> str:
        """
        Send a query to the OpenAI API.

        Args:
            prompt: The input prompt/question
            model: Model to use (gpt-5, gpt-5-mini, gpt-4.1)
            verbosity: Response verbosity level (low, medium, high)
            reasoning_effort: Depth of reasoning (minimal, medium, high)
            enable_web_search: Enable web search for GPT-4.1
            search_context_size: Web search context size (low, medium, high)

        Returns:
            The model's response text

        Raises:
            ValueError: If API key is invalid or parameters are incorrect
            Exception: If the API call fails
        """
        if not self.api_key or self.api_key.strip() == "":
            raise ValueError(
                "OpenAI API key is not configured. "
                "Please set it in the add-on configuration."
            )

        client = self._get_client()

        # Build request parameters
        params: Dict[str, Any] = {
            "model": model,
            "input": prompt
        }

        # Add tools for GPT-4.1 if web search is enabled
        if enable_web_search and model.startswith("gpt-4.1"):
            params["tools"] = [
                {
                    "type": "web_search_preview",
                    "search_context_size": search_context_size
                }
            ]

        # Add GPT-5 specific parameters
        if model.startswith("gpt-5"):
            params["verbosity"] = verbosity
            params["reasoning_effort"] = reasoning_effort

        try:
            # Make the API call
            response = client.responses.create(**params)
            return response.output_text

        except Exception as e:
            error_msg = str(e)
            if "authentication" in error_msg.lower() or "api key" in error_msg.lower():
                raise ValueError(
                    f"Authentication failed. Please check your API key: {error_msg}"
                )
            elif "rate limit" in error_msg.lower():
                raise Exception(
                    f"Rate limit exceeded. Please wait and try again: {error_msg}"
                )
            elif "model" in error_msg.lower():
                raise ValueError(
                    f"Invalid model or model not available: {error_msg}"
                )
            else:
                raise Exception(f"OpenAI API error: {error_msg}")

    def validate_api_key(self) -> bool:
        """
        Validate that the API key is working.

        Returns:
            True if API key is valid, False otherwise
        """
        try:
            # Try a minimal request to validate the key
            self.query(
                prompt="Hi",
                model="gpt-4.1",
                verbosity="low",
                reasoning_effort="minimal"
            )
            return True
        except Exception:
            return False
