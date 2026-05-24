import logging
from dataclasses import dataclass
from typing import Optional

import httpx

logger = logging.getLogger(__name__)

RATIO_TO_SIZE: dict[str, str] = {
    "4:3": "1024x768",
    "3:4": "768x1024",
    "1:1": "1024x1024",
    "16:9": "1024x576",
}

DEFAULT_MODEL = "dall-e-3"
REQUEST_TIMEOUT = 180


@dataclass
class ApiConfig:
    base_url: str
    api_key: str
    model: Optional[str] = None


class ImageApiError(Exception):
    def __init__(self, code: str, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(message)


def _build_config(api_config: Optional[dict]) -> ApiConfig:
    if not api_config:
        raise ImageApiError("API_KEY_INVALID", "缺少 API 配置")

    base_url = (api_config.get("base_url") or "").strip().rstrip("/")
    if not base_url:
        raise ImageApiError("API_URL_INVALID", "API 地址不能为空")

    api_key = (api_config.get("api_key") or "").strip()
    if not api_key:
        raise ImageApiError("API_KEY_INVALID", "API 密钥不能为空")

    model = (api_config.get("model") or "").strip() or None
    return ApiConfig(base_url=base_url, api_key=api_key, model=model)


def _resolve_size(ratio: str) -> str:
    size = RATIO_TO_SIZE.get(ratio)
    if not size:
        valid = ", ".join(RATIO_TO_SIZE.keys())
        raise ImageApiError(
            "API_REQUEST_FAILED",
            f"不支持的比例 {ratio}，可选值: {valid}",
        )
    return size


def _extract_image_url(data: dict) -> tuple[str, Optional[str]]:
    candidates: list[Optional[str]] = []

    for item in data.get("data", []):
        if isinstance(item, dict):
            candidates.append(item.get("image_url", {}).get("url"))
            candidates.append(item.get("url"))

    for choice in data.get("choices", []):
        if isinstance(choice, dict):
            content = choice.get("message", {}).get("content", "")
            if isinstance(content, str) and content.startswith("http"):
                candidates.append(content)

    if data.get("image_url"):
        candidates.append(data["image_url"])
    if data.get("url"):
        candidates.append(data["url"])

    for url in candidates:
        if url and isinstance(url, str) and url.startswith("http"):
            return url, None

    revised: Optional[str] = None
    for item in data.get("data", []):
        if isinstance(item, dict) and item.get("revised_prompt"):
            revised = item["revised_prompt"]
            break

    return "", revised


async def generate_image(prompt: str, ratio: str, api_config: Optional[dict]) -> dict:
    config = _build_config(api_config)
    size = _resolve_size(ratio)
    model = config.model or DEFAULT_MODEL

    base_url = config.base_url.rstrip('/')
    if base_url.endswith('/v1/images/generations'):
        url = base_url
    elif base_url.endswith('/v1/images'):
        url = f"{base_url}/generations"
    elif base_url.endswith('/v1/chat/completions'):
        url = base_url.replace('/v1/chat/completions', '/v1/images/generations')
    elif base_url.endswith('/v1'):
        url = f"{base_url}/images/generations"
    else:
        url = f"{base_url}/v1/images/generations"

    headers = {"Authorization": f"Bearer {config.api_key}", "Accept": "application/json"}
    payload = {
        "prompt": prompt,
        "model": model,
        "n": 1,
        "size": size,
        "quality": "medium",
    }

    logger.info("Generate image request: url=%s, model=%s, size=%s", url, model, size)

    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:
            response = await client.post(url, headers=headers, json=payload)
    except httpx.TimeoutException:
        raise ImageApiError("API_TIMEOUT", f"请求超时（{REQUEST_TIMEOUT}秒）")
    except httpx.ConnectError:
        raise ImageApiError("API_URL_INVALID", f"无法连接到 {config.base_url}")
    except httpx.HTTPError as e:
        raise ImageApiError("API_REQUEST_FAILED", f"请求失败: {e}")

    logger.info("Generate image response: status=%s", response.status_code)

    if response.status_code in (401, 403):
        raise ImageApiError("API_KEY_INVALID", "API 密钥无效或无权限")

    if response.status_code == 429:
        raise ImageApiError("API_REQUEST_FAILED", "请求过于频繁或额度不足")

    if response.status_code >= 500:
        raise ImageApiError("API_REQUEST_FAILED", f"上游服务异常 (HTTP {response.status_code})")

    if response.status_code >= 400:
        detail = ""
        try:
            body = response.json()
            detail = body.get("error", {}).get("message", "") or body.get("message", "")
        except Exception:
            detail = response.text[:300]
        raise ImageApiError("API_REQUEST_FAILED", f"请求失败 (HTTP {response.status_code}): {detail}")

    try:
        data = response.json()
    except Exception:
        raise ImageApiError("API_REQUEST_FAILED", "接口返回非 JSON 内容")

    image_url, revised_prompt = _extract_image_url(data)
    if not image_url:
        raise ImageApiError("API_REQUEST_FAILED", "未从响应中解析到图片 URL")

    result: dict = {"image_url": image_url}
    if revised_prompt:
        result["revised_prompt"] = revised_prompt
    return result
