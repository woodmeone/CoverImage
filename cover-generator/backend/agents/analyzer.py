import json
import os
from pathlib import Path
from typing import TypedDict, List, Optional

import httpx
from langgraph.graph import StateGraph, END

REFERENCES_DIR = Path(__file__).resolve().parents[3] / "cover-prompt-forge" / "references"

VALID_CONTENT_TYPES = {"knowledge", "opinion", "vlog", "product", "story", "tech"}
VALID_EMOTIONS = {"professional", "playful", "mysterious", "warm", "tech", "retro"}

TEMPLATE_MAP = {
    "tech": "E",
    "knowledge": "A",
    "opinion": "C",
    "vlog": "B",
    "story": "A",
    "product": "A",
}

COLOR_SCHEME_MAP = {
    "tech": "dark_tech",
    "professional": "midnight_gold",
    "warm": "warm_orange",
    "playful": "sakura_pink",
    "mysterious": "midnight_blue",
    "retro": "vintage_paper",
}

TYPOGRAPHY_MAP = {
    "tech": "gothic_bold",
    "professional": "sans_serif",
    "warm": "rounded",
    "playful": "rounded",
    "mysterious": "serif",
    "retro": "serif",
}

TEXTURE_MAP = {
    "tech": "pixel_grid",
    "professional": "subtle_grain",
    "warm": "paper_texture",
    "playful": "halftone",
    "mysterious": "noise_overlay",
    "retro": "vintage_worn",
}

SUBJECT_MAP = {
    "tech": "机器人角色，科技感",
    "knowledge": "学者形象，书卷气息",
    "opinion": "演讲者，自信表达",
    "vlog": "生活场景，温暖氛围",
    "story": "故事主角，情感叙事",
    "product": "产品特写，精致展示",
}


class AnalyzerState(TypedDict):
    content: str
    file_type: str
    ratio: str
    theme: Optional[str]
    content_type: Optional[str]
    emotion: Optional[str]
    keywords: List[str]
    recommendation: Optional[dict]


from utils.llm_config import get_llm_config

def _get_llm_config() -> dict:
    return get_llm_config()


async def _call_llm(system_prompt: str, user_prompt: str) -> str:
    config = _get_llm_config()
    if not config["api_key"]:
        raise ValueError("LLM_API_KEY environment variable is not set")

    url = f"{config['base_url'].rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {config['api_key']}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": config["model"],
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.3,
        "max_tokens": 512,
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]


async def parse_content(state: AnalyzerState) -> AnalyzerState:
    content = state["content"]
    file_type = state.get("file_type", "text")

    truncated = content[:2000] if len(content) > 2000 else content

    system_prompt = (
        "你是一个内容分析助手。请分析用户给出的内容，提取主题和3-5个关键词。"
        '请严格以JSON格式返回：{"theme": "主题", "keywords": ["关键词1", "关键词2", "关键词3"]}'
        "只返回JSON，不要其他文字。"
    )
    user_prompt = f"文件类型：{file_type}\n\n内容：\n{truncated}"

    try:
        raw = await _call_llm(system_prompt, user_prompt)
        result = json.loads(raw.strip().strip("`").removeprefix("json").strip())
        theme = result.get("theme", "")
        keywords = result.get("keywords", [])
    except Exception:
        theme = ""
        keywords = []

    if not keywords:
        words = [w for w in truncated.split() if len(w) > 1][:5]
        keywords = words

    return {
        **state,
        "theme": theme,
        "keywords": keywords,
    }


async def classify_content(state: AnalyzerState) -> AnalyzerState:
    content = state["content"]
    theme = state.get("theme", "")
    keywords = state.get("keywords", [])

    truncated = content[:1500] if len(content) > 1500 else content
    keywords_str = "、".join(keywords) if keywords else "无"

    system_prompt = (
        "你是一个内容分类助手。请根据以下内容判断属于哪种类型。"
        "可选类型：knowledge（知识科普）、opinion（观点评论）、vlog（生活记录）、"
        "product（产品展示）、story（情感故事）、tech（科技技术）。"
        '请严格只返回类型名称，例如：tech'
    )
    user_prompt = (
        f"主题：{theme}\n关键词：{keywords_str}\n\n内容：\n{truncated}"
    )

    try:
        raw = await _call_llm(system_prompt, user_prompt)
        content_type = raw.strip().lower()
        if content_type not in VALID_CONTENT_TYPES:
            content_type = "knowledge"
    except Exception:
        content_type = "knowledge"

    return {
        **state,
        "content_type": content_type,
    }


async def detect_emotion(state: AnalyzerState) -> AnalyzerState:
    content = state["content"]
    content_type = state.get("content_type", "knowledge")

    truncated = content[:1500] if len(content) > 1500 else content

    system_prompt = (
        "你是一个情感分析助手。请分析以下内容的情感调性。"
        "可选调性：professional（专业）、playful（活泼）、mysterious（神秘）、"
        "warm（温暖）、tech（科技感）、retro（复古）。"
        '请严格只返回调性名称，例如：tech'
    )
    user_prompt = f"内容类型：{content_type}\n\n内容：\n{truncated}"

    try:
        raw = await _call_llm(system_prompt, user_prompt)
        emotion = raw.strip().lower()
        if emotion not in VALID_EMOTIONS:
            emotion = "professional"
    except Exception:
        emotion = "professional"

    return {
        **state,
        "emotion": emotion,
    }


def recommend_params(state: AnalyzerState) -> AnalyzerState:
    content_type = state.get("content_type", "knowledge")
    emotion = state.get("emotion", "professional")
    ratio = state.get("ratio", "4:3")
    theme = state.get("theme", "")
    keywords = state.get("keywords", [])

    template = TEMPLATE_MAP.get(content_type, "A")
    color_scheme = COLOR_SCHEME_MAP.get(emotion, "midnight_gold")
    if content_type == "product":
        color_scheme = "pure_white"
    typography = TYPOGRAPHY_MAP.get(emotion, "sans_serif")
    texture = TEXTURE_MAP.get(emotion, "subtle_grain")
    subject_element = SUBJECT_MAP.get(content_type, "主题相关元素")

    primary_copy = _generate_primary_copy(theme, keywords)
    secondary_copy = _generate_secondary_copy(theme, content_type)

    recommendation = {
        "primary_copy": primary_copy,
        "secondary_copy": secondary_copy,
        "template": template,
        "color_scheme": color_scheme,
        "typography": typography,
        "texture": texture,
        "subject_element": subject_element,
    }

    return {
        **state,
        "recommendation": recommendation,
    }


def _generate_primary_copy(theme: str, keywords: list) -> str:
    if theme:
        if len(theme) > 8:
            return theme[:8]
        return theme
    if keywords:
        return keywords[0] if len(keywords[0]) <= 8 else keywords[0][:8]
    return "精彩内容"


def _generate_secondary_copy(theme: str, content_type: str) -> str:
    type_labels = {
        "tech": "技术前沿",
        "knowledge": "深度解读",
        "opinion": "独家观点",
        "vlog": "生活记录",
        "story": "情感故事",
        "product": "好物推荐",
    }
    label = type_labels.get(content_type, "精选内容")
    if theme:
        return f"{label}·{theme[:12]}" if len(theme) <= 12 else f"{label}·{theme[:12]}"
    return label


def _build_graph() -> StateGraph:
    graph = StateGraph(AnalyzerState)
    graph.add_node("parse", parse_content)
    graph.add_node("classify", classify_content)
    graph.add_node("emotion", detect_emotion)
    graph.add_node("recommend", recommend_params)

    graph.set_entry_point("parse")
    graph.add_edge("parse", "classify")
    graph.add_edge("classify", "emotion")
    graph.add_edge("emotion", "recommend")
    graph.add_edge("recommend", END)

    return graph


_compiled_graph = None


def get_analyzer_graph():
    global _compiled_graph
    if _compiled_graph is None:
        g = _build_graph()
        _compiled_graph = g.compile()
    return _compiled_graph


async def run_analysis(content: str, file_type: str, ratio: str) -> dict:
    graph = get_analyzer_graph()

    initial_state: AnalyzerState = {
        "content": content,
        "file_type": file_type,
        "ratio": ratio,
        "theme": None,
        "content_type": None,
        "emotion": None,
        "keywords": [],
        "recommendation": None,
    }

    result = await graph.ainvoke(initial_state)

    return {
        "parsed": {
            "theme": result.get("theme", ""),
            "content_type": result.get("content_type", "knowledge"),
            "emotion": result.get("emotion", "professional"),
            "keywords": result.get("keywords", []),
        },
        "recommendation": result.get("recommendation", {}),
    }
