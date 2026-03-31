"""
AI Reiner LLM Service

Handles LLM API calls for different providers (Anthropic, OpenAI, DeepSeek).
"""

import asyncio
from typing import Optional, Dict, Any
from anthropic import Anthropic
from openai import OpenAI
import httpx
import logging

from models import CaptureRequest, DocumentType, RefinedContent
from config import get_settings, reload_settings

# Import local LLM service
try:
    from .local_llm import get_local_llm_service
    LOCAL_LLM_AVAILABLE = True
except ImportError:
    LOCAL_LLM_AVAILABLE = False

# Import mock LLM service for testing
from .mock_llm import get_mock_llm_service
MOCK_LLM_AVAILABLE = True


logger = logging.getLogger(__name__)


class LLMService:
    """Service for interacting with LLM providers."""

    # Supported providers
    PROVIDERS = ["mock", "local", "anthropic", "openai", "deepseek"]

    def __init__(self):
        self.settings = get_settings()
        self._anthropic_client: Optional[Anthropic] = None
        self._openai_client: Optional[OpenAI] = None
        self._deepseek_client: Optional[OpenAI] = None  # DeepSeek uses OpenAI-compatible API

    def reload_settings(self) -> None:
        """Reload settings from environment."""
        self.settings = reload_settings()
        # Clear cached clients to force re-initialization with new keys
        self._anthropic_client = None
        self._openai_client = None
        self._deepseek_client = None
        logger.info("Settings reloaded")

    def switch_provider(self, provider: str) -> Dict[str, Any]:
        """
        Switch to a different LLM provider at runtime.

        Args:
            provider: Provider name (mock, local, anthropic, openai, deepseek)

        Returns:
            Dict with status and current provider info

        Raises:
            ValueError: If provider is not supported
        """
        if provider not in self.PROVIDERS:
            raise ValueError(
                f"Unsupported provider: {provider}. "
                f"Supported providers: {', '.join(self.PROVIDERS)}"
            )

        old_provider = self.settings.llm_provider
        self.settings.llm_provider = provider

        # Clear cached clients
        self._anthropic_client = None
        self._openai_client = None
        self._deepseek_client = None

        logger.info(f"Switched provider from {old_provider} to {provider}")

        return {
            "status": "success",
            "old_provider": old_provider,
            "new_provider": provider,
            "model": self.settings.llm_model
        }

    def get_provider_info(self) -> Dict[str, Any]:
        """Get information about current provider configuration."""
        provider = self.settings.llm_provider
        info = {
            "provider": provider,
            "model": self.settings.effective_model,
            "max_tokens": self.settings.max_tokens,
            "temperature": self.settings.temperature,
        }

        # Add provider-specific info
        if provider == "anthropic":
            info["api_key_configured"] = bool(self.settings.anthropic_api_key)
            info["available_models"] = [
                "claude-sonnet-4-6",
                "claude-sonnet-4-5",
                "claude-3-5-sonnet-20241022",
                "claude-3-haiku-20240307"
            ]
        elif provider == "openai":
            info["api_key_configured"] = bool(self.settings.openai_api_key)
            info["available_models"] = [
                "gpt-4o",
                "gpt-4o-mini",
                "gpt-4-turbo",
                "gpt-3.5-turbo"
            ]
        elif provider == "deepseek":
            info["api_key_configured"] = bool(self.settings.deepseek_api_key)
            info["available_models"] = [
                "deepseek-chat",
                "deepseek-coder"
            ]
        elif provider == "local":
            info["model_path"] = str(self.settings.local_model_path or "Not configured")
            info["llama_cpp_available"] = LOCAL_LLM_AVAILABLE
        elif provider == "mock":
            info["description"] = "Mock provider for testing"

        info["supported_providers"] = self.PROVIDERS

        return info

    @property
    def anthropic(self) -> Anthropic:
        """Get or create Anthropic client."""
        if self._anthropic_client is None:
            api_key = self.settings.anthropic_api_key
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY not set")
            self._anthropic_client = Anthropic(api_key=api_key)
        return self._anthropic_client

    @property
    def openai(self) -> OpenAI:
        """Get or create OpenAI client."""
        if self._openai_client is None:
            api_key = self.settings.openai_api_key
            if not api_key:
                raise ValueError("OPENAI_API_KEY not set")
            self._openai_client = OpenAI(api_key=api_key)
        return self._openai_client

    @property
    def deepseek(self) -> OpenAI:
        """Get or create DeepSeek client (uses OpenAI-compatible API)."""
        if self._deepseek_client is None:
            api_key = self.settings.deepseek_api_key
            if not api_key:
                raise ValueError("DEEPSEEK_API_KEY not set")
            # DeepSeek uses OpenAI-compatible API
            self._deepseek_client = OpenAI(
                api_key=api_key,
                base_url="https://api.deepseek.com"
            )
        return self._deepseek_client

    def _build_prompt(self, capture: CaptureRequest) -> str:
        """Build the system prompt based on document type."""
        prompts = {
            DocumentType.RESEARCH: self._research_prompt(),
            DocumentType.DESIGN: self._design_prompt(),
            DocumentType.ISSUE: self._issue_prompt(),
        }
        return prompts.get(capture.type, self._research_prompt())

    def _research_prompt(self) -> str:
        """Generate system prompt for research documents."""
        return """You are an expert technical researcher. Analyze the conversation and extract:

1. **Core Summary**: A 2-3 sentence overview of the research topic and conclusion.

2. **Key Points**: Extract 5-7 key insights as bullet points. Focus on:
   - Performance metrics and benchmarks
   - Cost analysis
   - Technical feasibility
   - Comparison with alternatives
   - Recommendations

3. **Data Tables**: If performance data or comparisons are discussed, create a markdown table with relevant metrics.

4. **Code Snippets**: Extract and explain code examples that demonstrate key concepts or implementation details.

5. **Conclusion**: Provide a clear recommendation based on the research findings.

Format your response as structured JSON matching the RefinedContent schema."""

    def _design_prompt(self) -> str:
        """Generate system prompt for design documents."""
        return """You are a software architect. Analyze the conversation and extract:

1. **Core Summary**: A 2-3 sentence overview of the system or component being designed.

2. **Key Points**: Extract architectural decisions:
   - System boundaries and responsibilities
   - Key components and their relationships
   - Data flow and communication patterns
   - Technology choices and trade-offs

3. **Architecture Diagrams**: Create Mermaid flowchart diagrams showing:
   - Component relationships
   - Data flow
   - API interactions
   - Module dependencies

4. **Code Snippets**: Extract interface definitions, type definitions, or key implementation patterns.

5. **Conclusion**: Summarize the design approach and next steps.

Format your response as structured JSON matching the RefinedContent schema."""

    def _issue_prompt(self) -> str:
        """Generate system prompt for issue/debugging documents."""
        return """You are a senior debugging specialist. Analyze the conversation and extract:

1. **Core Summary**: A 2-3 sentence description of the problem and its resolution.

2. **Key Points**: Extract:
   - Root cause analysis
   - Symptoms and error messages
   - Investigation steps taken
   - Final solution
   - Prevention strategies

3. **Troubleshooting Steps**: Create a numbered list of steps to diagnose and fix the issue.

4. **Code Snippets**: Extract:
   - The problematic code (before)
   - The fixed code (after)
   - Any utility functions created

5. **Lessons Learned**: Key takeaways to avoid similar issues.

Format your response as structured JSON matching the RefinedContent schema."""

    def _build_user_message(self, capture: CaptureRequest) -> str:
        """Build the user message from capture data."""
        # Build context header
        parts = [f"# Context\n"]
        parts.append(f"- Project: {capture.context.workspace}")
        parts.append(f"- Type: {capture.type.value}")
        if capture.topic:
            parts.append(f"- Topic: {capture.topic}")
        if capture.context.active_file:
            parts.append(f"- File: {capture.context.active_file}")
        if capture.context.git_branch:
            parts.append(f"- Branch: {capture.context.git_branch}")
        parts.append("\n")

        # Add conversation
        parts.append("# Conversation\n")
        for msg in capture.messages:
            role = "User" if msg.role == "user" else "Assistant"
            parts.append(f"## {role}\n{msg.content}\n")

        # Add code blocks if present
        if capture.code_blocks:
            parts.append("\n# Code References\n")
            for i, block in enumerate(capture.code_blocks, 1):
                parts.append(f"## Code Block {i}\n")
                parts.append(f"```{block.language}\n{block.code}\n```\n")
                if block.context:
                    parts.append(f"*Context: {block.context}*\n")

        return "\n".join(parts)

    async def refine_conversation(self, capture: CaptureRequest) -> RefinedContent:
        """
        Refine a conversation using LLM.

        Args:
            capture: The captured conversation to refine

        Returns:
            RefinedContent: Structured refined content

        Raises:
            Exception: If LLM call fails after retries
        """
        settings = get_settings()
        max_retries = settings.retry_attempts

        for attempt in range(max_retries):
            try:
                if settings.llm_provider == "mock":
                    # Use mock LLM for testing
                    mock_service = get_mock_llm_service()
                    return await mock_service.refine_conversation(capture)
                elif settings.llm_provider == "local":
                    # Use local LLM service
                    if not LOCAL_LLM_AVAILABLE:
                        raise ImportError("Local LLM service not available. Install llama-cpp-python.")
                    local_service = get_local_llm_service()
                    return await local_service.refine_conversation(capture)
                elif settings.llm_provider == "anthropic":
                    return await self._refine_with_anthropic(capture)
                elif settings.llm_provider == "openai":
                    return await self._refine_with_openai(capture)
                elif settings.llm_provider == "deepseek":
                    return await self._refine_with_deepseek(capture)
                else:
                    raise ValueError(f"Unsupported provider: {settings.llm_provider}")

            except Exception as e:
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    raise Exception(f"LLM call failed after {max_retries} attempts: {str(e)}")

    async def _refine_with_anthropic(self, capture: CaptureRequest) -> RefinedContent:
        """Refine using Anthropic Claude API."""
        settings = get_settings()

        system_prompt = self._build_prompt(capture)
        user_message = self._build_user_message(capture)

        response = self.anthropic.messages.create(
            model=settings.llm_model,
            max_tokens=settings.max_tokens,
            temperature=settings.temperature,
            system=system_prompt,
            messages=[
                {"role": "user", "content": user_message}
            ]
        )

        # Parse the response into RefinedContent
        content_text = response.content[0].text
        return self._parse_refined_content(content_text)

    async def _refine_with_openai(self, capture: CaptureRequest) -> RefinedContent:
        """Refine using OpenAI API."""
        settings = get_settings()

        system_prompt = self._build_prompt(capture)
        user_message = self._build_user_message(capture)

        response = self.openai.chat.completions.create(
            model=settings.llm_model,
            max_tokens=settings.max_tokens,
            temperature=settings.temperature,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ]
        )

        content_text = response.choices[0].message.content
        return self._parse_refined_content(content_text)

    async def _refine_with_deepseek(self, capture: CaptureRequest) -> RefinedContent:
        """
        Refine using DeepSeek API.

        DeepSeek uses an OpenAI-compatible API with their own models.
        """
        settings = get_settings()

        system_prompt = self._build_prompt(capture)
        user_message = self._build_user_message(capture)

        response = self.deepseek.chat.completions.create(
            model=settings.llm_model,
            max_tokens=settings.max_tokens,
            temperature=settings.temperature,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ]
        )

        content_text = response.choices[0].message.content
        return self._parse_refined_content(content_text)

    def _parse_refined_content(self, text: str) -> RefinedContent:
        """
        Parse LLM response into RefinedContent.

        This is a simplified parser. In production, you'd want more robust parsing.
        """
        import json
        import re

        # Try to extract JSON from the response
        json_match = re.search(r'```json\s*(.*?)\s*```', text, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group(1))
                return RefinedContent(**data)
            except (json.JSONDecodeError, TypeError):
                pass

        # Fallback: parse structured text
        return self._parse_text_content(text)

    def _parse_text_content(self, text: str) -> RefinedContent:
        """Parse non-JSON response into RefinedContent."""
        import re

        summary = ""
        key_points = []
        conclusion = ""

        current_section = None
        current_content = []

        for line in text.split("\n"):
            line = line.strip()
            if not line:
                continue

            if line.lower().startswith(("summary", "core summary", "## summary")):
                if current_section == "summary" and current_content:
                    summary = " ".join(current_content)
                current_section = "summary"
                current_content = []
            elif line.lower().startswith(("key points", "## key points")):
                if current_section == "summary" and current_content:
                    summary = " ".join(current_content)
                current_section = "key_points"
                current_content = []
            elif line.lower().startswith(("conclusion", "## conclusion")):
                if current_section == "key_points" and current_content:
                    key_points = [line.lstrip("-*").strip() for line in current_content if line]
                current_section = "conclusion"
                current_content = []
            elif line.startswith(("-", "*", "•")) and current_section == "key_points":
                key_points.append(line.lstrip("-*•").strip())
            else:
                current_content.append(line)

        # Capture remaining content
        if current_section == "summary" and current_content:
            summary = " ".join(current_content)
        elif current_section == "conclusion" and current_content:
            conclusion = " ".join(current_content)

        return RefinedContent(
            summary=summary or "No summary available",
            key_points=key_points or ["No key points extracted"],
            conclusion=conclusion or None
        )


# Global LLM service instance
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """Get or create global LLM service instance."""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
