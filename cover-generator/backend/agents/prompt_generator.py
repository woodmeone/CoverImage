import json
import os
import re
from pathlib import Path
from typing import TypedDict, Optional

import httpx
from langgraph.graph import StateGraph, END

REFERENCES_DIR = Path(__file__).resolve().parents[3] / "cover-prompt-forge" / "references"

RATIO_VARIANT_MAP = {
    "4:3": "4:3",
    "3:4": "3:4",
    "1:1": "4:3",
    "16:9": "4:3",
}

COLOR_SCHEME_PROMPTS = {
    "dark_tech": "near-black #0D0D0D background with cool dark gray #111318 tint, subtle light gray grid lines at 10-15% opacity, radial gradient glow at 20-35% opacity, extremely subtle film grain noise overlay at 5-8% opacity",
    "midnight_gold": "dark navy blue #1a1a2e background, white #ffffff text, metallic gold #e6b422 accents",
    "pure_white": "clean light gray #f5f5f7 background, near-black #1d1d1f text, blue #007aff accent",
    "warm_orange": "warm cream #fff3e0 background, dark gray #2d2d2d text, vibrant orange #ff6d00 accent",
    "forest_green": "deep forest green #1b4332 background, white text, mint green #95d5b2 accent",
    "sakura_pink": "soft pink #fff0f5 background, deep rose #4a0e2e text, hot pink #ff69b4 accent",
    "vaporwave": "vaporwave gradient purple to blue background, white text, neon green #00ff9f and magenta #ff00ff accents, cyan #00d9ff highlights",
    "flame_red": "deep red #7f1d1d background, white or warm gold text, bright red #ef4444 accents",
    "midnight_blue": "midnight blue #0f172a background, silver-white #e2e8f0 text, electric blue #3b82f6 accents",
    "cyberpunk": "deep purple-black #0a0a1a background, neon magenta #FF4DCF and electric cyan #00CFFF accents, white text with magenta or cyan outer glow, high saturation contrast, cyberpunk aesthetic",
}

TYPOGRAPHY_PROMPTS = {
    "gothic_bold": "ultra-bold heavy Chinese text, thick dark outline stroke + hard drop shadow, bright theme color",
    "serif": "elegant serif font, refined typography, classic letterforms, sophisticated text",
    "sans_serif": "bold sans-serif font, clean modern typography, geometric letterforms, strong impactful text",
    "rounded": "rounded font, soft typography, friendly letterforms, playful rounded edges",
    "script": "handwritten script font, calligraphic text, brush stroke typography, personal handwritten style",
    "display": "decorative display font, stylized typography, unique custom lettering, thematic text design",
}

TEXTURE_PROMPTS = {
    "pixel_grid": "subtle grid pattern, geometric line texture, digital matrix background, circuit-like lines",
    "subtle_grain": "film grain texture, subtle noise overlay, fine grain pattern, photographic texture",
    "paper_texture": "paper texture background, subtle fiber pattern, natural paper grain, organic surface",
    "halftone": "halftone grid pattern, ben-day dots overlay, screen-print halftone texture, retro dot matrix",
    "noise_overlay": "fine grain texture, subtle noise overlay, slight grit texture, organic surface quality",
    "vintage_worn": "vintage worn texture, aged appearance, distressed edges, faded colors, stains and scratches",
    "glitch": "glitch effect, digital distortion, RGB split, chromatic aberration, scan lines",
    "watercolor": "watercolor wash texture, soft color bleeding, ink diffusion effect, fluid art texture",
    "metallic": "metallic texture, brushed metal surface, chrome reflection, polished steel",
    "frosted_glass": "frosted glass effect, blurred background, matte texture, soft focus overlay",
}

TEMPLATE_DESCRIPTIONS = {
    "A": "左图右文/上图下文拼贴风，知识/解说/情感故事类，撕裂纸边缘拼贴效果",
    "B": "上图下文/满版竖排，Vlog/情感类，电影感氛围",
    "C": "大字报型，观点/金句类，文字即视觉焦点",
    "D": "电影感型，故事/影视类，电影海报质感",
    "E": "暗色科技拼贴风，IT/科技/游戏类，三明治层次+高冲击力",
}


class PromptGenState(TypedDict):
    ratio: str
    template: str
    color_scheme: str
    typography: str
    texture: str
    subject_element: str
    primary_copy: str
    secondary_copy: str
    modules: Optional[dict]
    full_prompt: Optional[str]
    simple_prompt: Optional[str]
    design_notes: Optional[str]
    _template_data: Optional[dict]
    _variant_key: Optional[str]
    _variant_modules: Optional[dict]
    _shared_modules: Optional[dict]


from utils.llm_config import get_llm_config

def _get_llm_config() -> dict:
    return get_llm_config()


async def _call_llm(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.3,
    max_tokens: int = 1024,
) -> str:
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
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]


def _parse_module_content(text: str) -> dict:
    modules = {}
    pattern = r"\*\*(COMPOSITION|SUBJECT|TYPOGRAPHY|COLOR|TEXTURE|STYLE)[：:]\*\*\s*\n```\n(.*?)\n```"
    for m in re.finditer(pattern, text, re.DOTALL):
        module_name = m.group(1).lower()
        content = m.group(2).strip()
        modules[module_name] = content
    return modules


def _parse_templates(md_content: str) -> dict:
    templates = {}

    template_pattern = r"###\s+模板([A-Z])[：:]"
    template_starts = [(m.group(1), m.start()) for m in re.finditer(template_pattern, md_content)]

    for i, (name, start) in enumerate(template_starts):
        end = template_starts[i + 1][1] if i + 1 < len(template_starts) else len(md_content)
        section = md_content[start:end]

        template_data: dict = {
            "shared": {},
            "4:3": {},
            "3:4": {},
        }

        shared_match = re.search(
            rf"####\s+{name}-共享层.*?\n(.*?)(?=####|\Z)", section, re.DOTALL
        )
        if shared_match:
            template_data["shared"] = _parse_module_content(shared_match.group(1))

        variant_43_match = re.search(
            rf"####\s+{name}-\[4:3\s*变体\].*?\n(.*?)(?=####|\Z)", section, re.DOTALL
        )
        if variant_43_match:
            template_data["4:3"] = _parse_module_content(variant_43_match.group(1))

        variant_34_match = re.search(
            rf"####\s+{name}-\[3:4\s*变体\].*?\n(.*?)(?=####|\Z)", section, re.DOTALL
        )
        if variant_34_match:
            template_data["3:4"] = _parse_module_content(variant_34_match.group(1))

        templates[name] = template_data

    if "A" in templates and templates["A"]["shared"]:
        default_shared = templates["A"]["shared"]
        for name in ["B", "C", "D"]:
            if name in templates and not templates[name]["shared"]:
                templates[name]["shared"] = default_shared.copy()

    return templates


_templates_cache: Optional[dict] = None


def _load_templates_from_file() -> dict:
    global _templates_cache
    if _templates_cache is not None:
        return _templates_cache

    templates_path = REFERENCES_DIR / "templates.md"
    if not templates_path.exists():
        return {}

    md_content = templates_path.read_text(encoding="utf-8")
    _templates_cache = _parse_templates(md_content)
    return _templates_cache


def load_template(state: PromptGenState) -> PromptGenState:
    template_name = state.get("template", "A")

    try:
        templates = _load_templates_from_file()
        template_data = templates.get(template_name, templates.get("A", {}))
    except Exception:
        template_data = {}

    return {
        **state,
        "_template_data": template_data,
    }


def select_variant(state: PromptGenState) -> PromptGenState:
    ratio = state.get("ratio", "4:3")
    template_data = state.get("_template_data", {})

    variant_key = RATIO_VARIANT_MAP.get(ratio, "4:3")

    variant_modules = template_data.get(variant_key, {})
    shared_modules = template_data.get("shared", {})

    return {
        **state,
        "_variant_key": variant_key,
        "_variant_modules": variant_modules,
        "_shared_modules": shared_modules,
    }


async def assemble_modules(state: PromptGenState) -> PromptGenState:
    variant_modules = state.get("_variant_modules", {})
    shared_modules = state.get("_shared_modules", {})

    color_scheme = state.get("color_scheme", "dark_tech")
    typography = state.get("typography", "gothic_bold")
    texture = state.get("texture", "pixel_grid")
    subject_element = state.get("subject_element", "")
    primary_copy = state.get("primary_copy", "")
    secondary_copy = state.get("secondary_copy", "")
    template_name = state.get("template", "A")
    ratio = state.get("ratio", "4:3")
    variant_key = state.get("_variant_key", "4:3")

    composition_template = variant_modules.get("composition", "")
    typography_template = variant_modules.get("typography", "")
    subject_template = shared_modules.get("subject", "")
    color_template = shared_modules.get("color", "")
    texture_template = shared_modules.get("texture", "")

    color_prompt = COLOR_SCHEME_PROMPTS.get(color_scheme, color_scheme)
    typography_prompt = TYPOGRAPHY_PROMPTS.get(typography, typography)
    texture_prompt = TEXTURE_PROMPTS.get(texture, texture)
    template_desc = TEMPLATE_DESCRIPTIONS.get(template_name, "")

    system_prompt = (
        "你是一个专业的封面设计 Prompt 工程师。你的任务是根据模板和用户输入，"
        "组装一个完整的、用于AI图像生成的 Prompt。"
        "Prompt 必须包含 6 个模块：COMPOSITION、STYLE、SUBJECT、TYPOGRAPHY、COLOR、TEXTURE。"
        "每个模块只描述自己维度的事，不跨越到其他模块。"
        "SUBJECT 段不包含文字信息，TYPOGRAPHY 段不描述人物外貌。"
        "COMPOSITION 只描述骨架（在哪里/怎么分/多少留白），不描述放什么。"
        "图文交叉效果写进 TYPOGRAPHY 段。"
        "模块之间用空行分隔，模块标题大写。"
        "请严格以JSON格式返回："
        '{"composition": "...", "style": "...", "subject": "...", "typography": "...", "color": "...", "texture": "..."}'
        "只返回JSON，不要其他文字。"
    )

    user_prompt = (
        f"模板：{template_name}（{template_desc}）\n"
        f"比例：{ratio}\n"
        f"主标题：{primary_copy}\n"
        f"副标题：{secondary_copy}\n"
        f"主体元素：{subject_element}\n\n"
        f"--- 模板参考内容 ---\n"
        f"COMPOSITION模板（{variant_key}变体）：\n{composition_template}\n\n"
        f"SUBJECT模板（共享层）：\n{subject_template}\n\n"
        f"TYPOGRAPHY模板（{variant_key}变体）：\n{typography_template}\n\n"
        f"COLOR模板（共享层）：\n{color_template}\n\n"
        f"TEXTURE模板（共享层）：\n{texture_template}\n\n"
        f"--- 用户选择的设计参数 ---\n"
        f"配色方案：{color_prompt}\n"
        f"字体风格：{typography_prompt}\n"
        f"材质纹理：{texture_prompt}\n\n"
        f"请根据以上信息，生成6个模块的完整Prompt内容。"
        f"COMPOSITION和TYPOGRAPHY基于模板的{variant_key}变体。"
        f"STYLE模块描述整体视觉风格方向，综合模板特征和设计参数。"
        f"将模板中的占位符（如{{main_title}}替换为{primary_copy}、{{subtitle}}替换为{secondary_copy}、"
        f"{{theme_color}}替换为配色方案中的主题色、{{character_description}}替换为{subject_element}等）替换为实际内容。"
    )

    try:
        raw = await _call_llm(system_prompt, user_prompt, temperature=0.4, max_tokens=2048)
        result = json.loads(raw.strip().strip("`").removeprefix("json").strip())
        modules = {
            "composition": result.get("composition", ""),
            "style": result.get("style", ""),
            "subject": result.get("subject", ""),
            "typography": result.get("typography", ""),
            "color": result.get("color", ""),
            "texture": result.get("texture", ""),
        }
    except Exception:
        composition = composition_template.replace("{main_title}", primary_copy).replace(
            "{subtitle}", secondary_copy
        )
        typography_text = typography_template.replace("{main_title}", primary_copy).replace(
            "{subtitle}", secondary_copy
        ).replace("{text_color}", "white")
        subject_text = subject_template.replace("[主体描述]", subject_element or "main subject").replace(
            "{character_description}", subject_element or "main character"
        )
        color_text = (
            color_template.replace("[背景色]", color_prompt)
            .replace("[文字色]", "white")
            .replace("[点缀色]", "accent")
            if color_template
            else color_prompt
        )
        texture_text = (
            texture_template.replace("[材质纹理]", texture_prompt)
            if texture_template
            else texture_prompt
        )
        modules = {
            "composition": composition,
            "style": template_desc,
            "subject": subject_text,
            "typography": typography_text,
            "color": color_text,
            "texture": texture_text,
        }

    return {
        **state,
        "modules": modules,
    }


async def generate_output(state: PromptGenState) -> PromptGenState:
    modules = state.get("modules", {})
    template_name = state.get("template", "A")

    if not modules:
        return {
            **state,
            "full_prompt": "",
            "simple_prompt": "",
            "design_notes": "",
        }

    full_prompt = (
        f"COMPOSITION:\n{modules.get('composition', '')}\n\n"
        f"STYLE:\n{modules.get('style', '')}\n\n"
        f"SUBJECT:\n{modules.get('subject', '')}\n\n"
        f"TYPOGRAPHY:\n{modules.get('typography', '')}\n\n"
        f"COLOR:\n{modules.get('color', '')}\n\n"
        f"TEXTURE:\n{modules.get('texture', '')}"
    )

    system_prompt = (
        "你是一个专业的封面设计 Prompt 工程师。请根据以下完整的6模块Prompt，"
        "生成：1. 一个简化版Prompt（保留最关键的设计指令，200字以内）"
        "2. 一段设计说明（描述这个封面的设计风格和适用场景，50字以内）"
        '请严格以JSON格式返回：{"simple_prompt": "...", "design_notes": "..."}'
        "只返回JSON，不要其他文字。"
    )

    user_prompt = f"模板：{template_name}\n\n完整Prompt：\n{full_prompt}"

    try:
        raw = await _call_llm(system_prompt, user_prompt, temperature=0.3, max_tokens=512)
        result = json.loads(raw.strip().strip("`").removeprefix("json").strip())
        simple_prompt = result.get("simple_prompt", full_prompt[:200])
        design_notes = result.get("design_notes", "")
    except Exception:
        simple_prompt = full_prompt[:200]
        design_notes = TEMPLATE_DESCRIPTIONS.get(template_name, "")

    return {
        **state,
        "full_prompt": full_prompt,
        "simple_prompt": simple_prompt,
        "design_notes": design_notes,
    }


def _build_graph() -> StateGraph:
    graph = StateGraph(PromptGenState)
    graph.add_node("load", load_template)
    graph.add_node("variant", select_variant)
    graph.add_node("assemble", assemble_modules)
    graph.add_node("output", generate_output)

    graph.set_entry_point("load")
    graph.add_edge("load", "variant")
    graph.add_edge("variant", "assemble")
    graph.add_edge("assemble", "output")
    graph.add_edge("output", END)

    return graph


_compiled_graph = None


def get_prompt_generator_graph():
    global _compiled_graph
    if _compiled_graph is None:
        g = _build_graph()
        _compiled_graph = g.compile()
    return _compiled_graph


async def run_prompt_generation(
    ratio: str,
    primary_copy: str,
    secondary_copy: str,
    template: str,
    color_scheme: str,
    typography: str,
    texture: str,
    subject_element: str,
) -> dict:
    graph = get_prompt_generator_graph()

    initial_state: PromptGenState = {
        "ratio": ratio,
        "template": template,
        "color_scheme": color_scheme,
        "typography": typography,
        "texture": texture,
        "subject_element": subject_element,
        "primary_copy": primary_copy,
        "secondary_copy": secondary_copy,
        "modules": None,
        "full_prompt": None,
        "simple_prompt": None,
        "design_notes": None,
        "_template_data": None,
        "_variant_key": None,
        "_variant_modules": None,
        "_shared_modules": None,
    }

    result = await graph.ainvoke(initial_state)

    return {
        "full_prompt": result.get("full_prompt", ""),
        "simple_prompt": result.get("simple_prompt", ""),
        "modules": result.get("modules", {}),
        "design_notes": result.get("design_notes", ""),
    }
