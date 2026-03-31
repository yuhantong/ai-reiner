"""
AI Reiner Local LLM Service

Handles local LLM inference using llama-cpp-python.
"""

import asyncio
from pathlib import Path
from typing import Optional
import logging

try:
    from llama_cpp import Llama
    LLAMA_AVAILABLE = True
except ImportError:
    LLAMA_AVAILABLE = False

from models import CaptureRequest, DocumentType, RefinedContent
from config import get_settings


logger = logging.getLogger(__name__)


class LocalLLMService:
    """Service for local LLM inference using llama-cpp-python."""

    def __init__(self):
        self.settings = get_settings()
        self._model: Optional[Llama] = None
        self._model_path: Optional[Path] = None

    def _get_model_path(self) -> Path:
        """Get the path to the local model file."""
        # Check settings first
        if self.settings.local_model_path:
            model_path = Path(self.settings.local_model_path)
            if model_path.exists():
                return model_path
            raise FileNotFoundError(
                f"Local model not found at {model_path}. "
                f"Please check REFINER_LOCAL_MODEL_PATH setting."
            )

        # Default path
        default_path = self.settings.data_dir / "models" / "qwen2.5-3b-instruct-q4_k_m.gguf"

        if not default_path.exists():
            raise FileNotFoundError(
                f"Local model not found at {default_path}. "
                f"Please download a GGUF model or set REFINER_LOCAL_MODEL_PATH. "
                f"Recommended: Qwen/Qwen2.5-3B-Instruct-GGUF/qwen2.5-3b-instruct-q4_k_m.gguf"
            )

        return default_path

    def _load_model(self) -> Llama:
        """Load or get the cached model instance."""
        if self._model is not None and self._model_path == self._get_model_path():
            return self._model

        if not LLAMA_AVAILABLE:
            raise ImportError(
                "llama-cpp-python is not installed. "
                "Install it with: pip install llama-cpp-python"
            )

        model_path = self._get_model_path()

        logger.info(f"Loading local model from {model_path}...")

        self._model = Llama(
            model_path=str(model_path),
            n_ctx=4096,  # Context window
            n_threads=4,  # Number of CPU threads
            verbose=False,
        )

        self._model_path = model_path
        logger.info("Local model loaded successfully")

        return self._model

    def _build_prompt(self, capture: CaptureRequest) -> str:
        """Build the prompt based on document type."""
        # Simple prompt template for local models
        prompts = {
            DocumentType.RESEARCH: self._research_prompt(),
            DocumentType.DESIGN: self._design_prompt(),
            DocumentType.ISSUE: self._issue_prompt(),
        }

        system_prompt = prompts.get(capture.type, self._research_prompt())

        # Build conversation history
        conversation = []
        for msg in capture.messages:
            role = "user" if msg.role == "user" else "assistant"
            conversation.append(f"{role}: {msg.content}")

        conversation_str = "\n\n".join(conversation)

        # Combine system prompt and conversation
        full_prompt = f"""<|im_start|>system
{system_prompt}<|im_end|>
<|im_start|>user
{conversation_str}

请分析以上对话，并提供结构化的摘要，要求：
1. 核心摘要：2-3句话的概述
2. 关键要点：5-7个要点
3. 结论或建议：明确的行动建议

注意：
- 全部使用中文回答
- 关键要点用"-"开头列出
- 保持专业和简洁的语气<|im_end|>
<|im_start|>assistant
"""

        return full_prompt

    def _research_prompt(self) -> str:
        """Generate system prompt for research documents."""
        return """你是一位专业的技术研究专家。请分析对话内容并提取：
1. 核心摘要：2-3句话的概述，说明研究的主题和核心发现
2. 关键要点：5-7个关键见解（性能指标、成本分析、可行性、技术细节等）
3. 结论和建议：明确的结论和后续行动建议

要求：
- 使用专业但易懂的语言
- 关键要点用"-"开头
- 突出技术要点和实际应用价值"""

    def _design_prompt(self) -> str:
        """Generate system prompt for design documents."""
        return """你是一位资深的软件架构师。请分析对话内容并提取：
1. 核心摘要：2-3句话概述设计目标和方案
2. 关键要点：架构决策、组件设计、数据流、接口定义、技术选型等
3. 结论和建议：设计方案的优缺点分析和实施建议

要求：
- 清晰描述系统架构
- 突出设计权衡和考虑因素
- 关键要点用"-"开头
- 提供可执行的实施步骤"""

    def _issue_prompt(self) -> str:
        """Generate system prompt for issue documents."""
        return """你是一位经验丰富的问题排查专家。请分析对话内容并提取：
1. 核心摘要：2-3句话描述问题现象和根本原因
2. 问题分析：问题现象、根本原因、解决方案、验证方法
3. 经验总结：从这次问题中学到的经验
4. 避坑指南：如何避免类似问题再次发生

要求：
- 准确定位根本原因
- 提供清晰的解决步骤
- 强调预防措施
- 使用"-"列出关键要点"""

    async def refine_conversation(self, capture: CaptureRequest) -> RefinedContent:
        """
        Refine a conversation using local LLM.

        Args:
            capture: The captured conversation to refine

        Returns:
            RefinedContent: Structured refined content
        """
        try:
            model = self._load_model()

            # Build prompt
            prompt = self._build_prompt(capture)

            logger.info(f"Running local LLM inference for {capture.id}...")

            # Run inference (this is blocking, so run in thread pool)
            loop = asyncio.get_event_loop()
            output = await loop.run_in_executor(
                None,
                lambda: model(
                    prompt,
                    max_tokens=self.settings.max_tokens,
                    temperature=self.settings.temperature,
                    stop=["<|im_end|>", "<|endoftext|>"],
                    echo=False,
                )
            )

            # Extract response text
            response_text = output['choices'][0]['text'].strip()

            logger.info(f"Local LLM inference completed for {capture.id}")

            # Parse response into RefinedContent
            return self._parse_response(response_text)

        except Exception as e:
            logger.error(f"Error in local LLM inference: {str(e)}")
            # Return a fallback response
            return RefinedContent(
                summary=f"Error processing conversation: {str(e)}",
                key_points=["Local LLM inference failed"],
                conclusion="Please check the model file and try again"
            )

    def _parse_response(self, text: str) -> RefinedContent:
        """Parse LLM response into RefinedContent."""
        import re

        summary = ""
        key_points = []
        conclusion = ""

        # Extract summary
        summary_match = re.search(r'(?:Core Summary|summary)[:：]\s*(.*?)(?=\n\n|\n[0-9]|Key Points|$)', text, re.IGNORECASE | re.DOTALL)
        if summary_match:
            summary = summary_match.group(1).strip()
        else:
            # Use first paragraph as summary
            first_para = text.split('\n\n')[0]
            summary = first_para[:200]

        # Extract key points
        key_points_match = re.search(r'Key Points[:：]\s*(.*?)(?=Conclusion|$)', text, re.IGNORECASE | re.DOTALL)
        if key_points_match:
            points_text = key_points_match.group(1).strip()
            # Split by common bullet patterns
            points = re.split(r'[\n\r]+[-*•\d+\.\)]\s*', points_text)
            key_points = [p.strip() for p in points if p.strip() and len(p.strip()) > 10]
        else:
            # Fallback: split by lines
            lines = text.split('\n')
            key_points = [l.strip("-*• ").strip() for l in lines if l.strip() and len(l.strip()) > 20][:5]

        # Extract conclusion
        conclusion_match = re.search(r'Conclusion[:：]\s*(.*?)$', text, re.IGNORECASE | re.DOTALL)
        if conclusion_match:
            conclusion = conclusion_match.group(1).strip()

        # If still empty, use last part of text
        if not conclusion and len(text) > 200:
            conclusion = text[-200:]

        return RefinedContent(
            summary=summary or "No summary generated",
            key_points=key_points or ["No key points extracted"],
            conclusion=conclusion or None
        )


# Global local LLM service instance
_local_llm_service: Optional[LocalLLMService] = None


def get_local_llm_service() -> LocalLLMService:
    """Get or create global local LLM service instance."""
    global _local_llm_service
    if _local_llm_service is None:
        _local_llm_service = LocalLLMService()
    return _local_llm_service
