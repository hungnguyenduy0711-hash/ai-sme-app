"""AI engine: GPT-4o (chính) → fallback Claude (Anthropic) khi lỗi.

Key đọc từ biến môi trường qua config (KHÔNG hard-code).
"""
import logging

from openai import OpenAI, APIError, APITimeoutError, RateLimitError
from anthropic import Anthropic, APIError as AnthropicAPIError, APIConnectionError

from .config import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "Bạn là trợ lý AI hỗ trợ doanh nghiệp vừa và nhỏ (SME) tại Việt Nam. "
    "Hãy trả lời ngắn gọn, thân thiện, bằng tiếng Việt, giúp chủ doanh nghiệp "
    "giải quyết các vấn đề kinh doanh: bán hàng, marketing, chăm sóc khách hàng, "
    "quản lý, kế toán cơ bản."
)


def _call_openai(messages: list[dict]) -> str:
    client = OpenAI(api_key=settings.openai_api_key, timeout=30)
    resp = client.chat.completions.create(
        model=settings.openai_model,
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + messages,
        max_tokens=1024,
    )
    return resp.choices[0].message.content or ""


def _call_anthropic(messages: list[dict]) -> str:
    client = Anthropic(api_key=settings.anthropic_api_key, timeout=30)
    resp = client.messages.create(
        model=settings.anthropic_model,
        system=SYSTEM_PROMPT,
        messages=messages,
        max_tokens=1024,
    )
    return resp.content[0].text if resp.content else ""


def get_ai_response(messages: list[dict]) -> str:
    """Gọi GPT-4o trước; nếu lỗi (rate limit/timeout/lỗi API) thì fallback Claude."""
    # 1) OpenAI GPT-4o
    if settings.openai_api_key:
        try:
            return _call_openai(messages)
        except (RateLimitError, APITimeoutError, APIError) as exc:
            logger.warning("OpenAI lỗi (%s), chuyển sang Claude fallback.", exc)
        except Exception as exc:  # noqa: BLE001
            logger.warning("OpenAI lỗi không mong muốn (%s), chuyển sang Claude.", exc)

    # 2) Fallback Claude
    if settings.anthropic_api_key:
        try:
            return _call_anthropic(messages)
        except (AnthropicAPIError, APIConnectionError) as exc:
            logger.error("Claude fallback cũng lỗi: %s", exc)
        except Exception as exc:  # noqa: BLE001
            logger.error("Claude fallback lỗi không mong muốn: %s", exc)

    return (
        "Xin lỗi, hiện tại hệ thống AI chưa cấu hình được. "
        "Vui lòng kiểm tra OPENAI_API_KEY / ANTHROPIC_API_KEY trong file .env."
    )