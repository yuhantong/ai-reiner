"""
AI Reiner Mock LLM Service

For testing without a real LLM or API key.
"""

import asyncio
from typing import Optional
import logging

from models import CaptureRequest, DocumentType, RefinedContent
from config import get_settings


logger = logging.getLogger(__name__)


class MockLLMService:
    """Mock LLM service for testing."""

    async def refine_conversation(self, capture: CaptureRequest) -> RefinedContent:
        """
        Generate mock refined content for testing.

        Args:
            capture: The captured conversation to refine

        Returns:
            RefinedContent: Mock structured refined content
        """
        logger.info(f"Using mock LLM for {capture.id}")

        # Simulate processing delay
        await asyncio.sleep(0.5)

        # Generate mock response based on type
        if capture.type == DocumentType.RESEARCH:
            return self._mock_research_response(capture)
        elif capture.type == DocumentType.DESIGN:
            return self._mock_design_response(capture)
        else:
            return self._mock_issue_response(capture)

    def _mock_research_response(self, capture: CaptureRequest) -> RefinedContent:
        """Generate mock research response."""
        topic = capture.topic or "技术调研"

        return RefinedContent(
            summary=f"关于 {topic} 的技术调研。对比了多个方案，建议使用方案 B 作为最终选择。",
            key_points=[
                "方案 A 在性能上表现良好，但成本较高",
                "方案 B 性价比最优，适合当前场景",
                "方案 C 实现复杂度高，不建议采用",
                "建议进行小规模 PoC 验证方案 B",
                "预计实施周期：2-3 周"
            ],
            conclusion="推荐采用方案 B，并在验证后逐步推广到生产环境。"
        )

    def _mock_design_response(self, capture: CaptureRequest) -> RefinedContent:
        """Generate mock design response."""
        topic = capture.topic or "系统设计"

        return RefinedContent(
            summary=f"关于 {topic} 的系统架构设计。采用模块化设计，各组件通过 API 通信。",
            key_points=[
                "采用微服务架构，各模块独立部署",
                "使用 RESTful API 进行服务间通信",
                "引入消息队列处理异步任务",
                "使用 Redis 缓存热点数据",
                "数据库采用读写分离架构"
            ],
            conclusion="架构设计已完成，建议先进行技术评审后再开始实施。"
        )

    def _mock_issue_response(self, capture: CaptureRequest) -> RefinedContent:
        """Generate mock issue response."""
        topic = capture.topic or "问题调试"

        return RefinedContent(
            summary=f"关于 {topic} 的问题排查。根因是配置错误，已修复。",
            key_points=[
                "问题现象：服务无法启动",
                "根因分析：配置文件中端口冲突",
                "解决方案：修改配置文件使用不同端口",
                "验证方法：重启服务确认正常",
                "预防措施：添加配置校验逻辑"
            ],
            conclusion="问题已解决，建议在 CI 流程中增加配置检查步骤。"
        )


# Global mock LLM service instance
_mock_llm_service: Optional[MockLLMService] = None


def get_mock_llm_service() -> MockLLMService:
    """Get or create global mock LLM service instance."""
    global _mock_llm_service
    if _mock_llm_service is None:
        _mock_llm_service = MockLLMService()
    return _mock_llm_service
