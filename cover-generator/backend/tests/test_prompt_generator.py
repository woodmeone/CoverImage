import pytest
from unittest.mock import AsyncMock, patch

from agents.prompt_generator import (
    _parse_templates,
    _parse_module_content,
    load_template,
    select_variant,
    assemble_modules,
    generate_output,
    run_prompt_generation,
    PromptGenState,
    RATIO_VARIANT_MAP,
    COLOR_SCHEME_PROMPTS,
    TYPOGRAPHY_PROMPTS,
    TEXTURE_PROMPTS,
    TEMPLATE_DESCRIPTIONS,
)


SAMPLE_MD = """\
### 模板A：左图右文

#### A-共享层（所有比例复用）

**SUBJECT：**
```
subject A shared
```

**COLOR：**
```
color A shared
```

**TEXTURE：**
```
texture A shared
```

#### A-[4:3 变体] 左图右文

**COMPOSITION：**
```
composition A 4:3
```

**TYPOGRAPHY：**
```
typography A 4:3 {main_title}
```

#### A-[3:4 变体] 上图下文

**COMPOSITION：**
```
composition A 3:4
```

**TYPOGRAPHY：**
```
typography A 3:4 {main_title}
```

### 模板B：上图下文

#### B-共享层（所有比例复用）

同模板A共享层结构。

#### B-[4:3 变体] 上图下文

**COMPOSITION：**
```
composition B 4:3
```

**TYPOGRAPHY：**
```
typography B 4:3 {main_title}
```

#### B-[3:4 变体] 满版竖排

**COMPOSITION：**
```
composition B 3:4
```

**TYPOGRAPHY：**
```
typography B 3:4 {main_title}
```

### 模板C：大字报型

#### C-共享层（所有比例复用）

同模板A共享层结构。

#### C-[4:3 变体] 大字报横

**COMPOSITION：**
```
composition C 4:3
```

**TYPOGRAPHY：**
```
typography C 4:3 {main_title}
```

#### C-[3:4 变体] 大字报竖

**COMPOSITION：**
```
composition C 3:4
```

**TYPOGRAPHY：**
```
typography C 3:4 {main_title}
```

### 模板D：电影感型

#### D-共享层（所有比例复用）

同模板A共享层结构。

#### D-[4:3 变体] 电影感横

**COMPOSITION：**
```
composition D 4:3
```

**TYPOGRAPHY：**
```
typography D 4:3 {main_title}
```

#### D-[3:4 变体] 电影感竖

**COMPOSITION：**
```
composition D 3:4
```

**TYPOGRAPHY：**
```
typography D 3:4 {main_title}
```

### 模板E：暗色科技拼贴风

#### E-共享层（所有比例复用）

**SUBJECT：**
```
subject E shared {character_description}
```

**COLOR：**
```
color E shared
```

**TEXTURE：**
```
texture E shared
```

#### E-[4:3 变体] 暗色科技横

**COMPOSITION：**
```
composition E 4:3
```

**TYPOGRAPHY：**
```
typography E 4:3 {main_title}
```

#### E-[3:4 变体] 暗色科技竖

**COMPOSITION：**
```
composition E 3:4
```

**TYPOGRAPHY：**
```
typography E 3:4 {main_title}
```
"""


def _make_state(**overrides) -> PromptGenState:
    base: PromptGenState = {
        "ratio": "4:3",
        "template": "A",
        "color_scheme": "dark_tech",
        "typography": "gothic_bold",
        "texture": "pixel_grid",
        "subject_element": "机器人角色",
        "primary_copy": "AI技术",
        "secondary_copy": "技术前沿",
        "modules": None,
        "full_prompt": None,
        "simple_prompt": None,
        "design_notes": None,
        "_template_data": None,
        "_variant_key": None,
        "_variant_modules": None,
        "_shared_modules": None,
    }
    base.update(overrides)
    return base


class TestParseModuleContent:
    def test_extracts_all_six_modules(self):
        text = (
            "**COMPOSITION：**\n```\ncomp content\n```\n"
            "**STYLE：**\n```\nstyle content\n```\n"
            "**SUBJECT：**\n```\nsubject content\n```\n"
            "**TYPOGRAPHY：**\n```\ntypo content\n```\n"
            "**COLOR：**\n```\ncolor content\n```\n"
            "**TEXTURE：**\n```\ntexture content\n```\n"
        )
        result = _parse_module_content(text)
        assert result == {
            "composition": "comp content",
            "style": "style content",
            "subject": "subject content",
            "typography": "typo content",
            "color": "color content",
            "texture": "texture content",
        }

    def test_colon_variant(self):
        text = "**COMPOSITION:**\n```\ncomp content\n```\n"
        result = _parse_module_content(text)
        assert result["composition"] == "comp content"

    def test_empty_text(self):
        result = _parse_module_content("")
        assert result == {}

    def test_partial_modules(self):
        text = "**COMPOSITION：**\n```\ncomp content\n```\n**COLOR：**\n```\ncolor content\n```\n"
        result = _parse_module_content(text)
        assert "composition" in result
        assert "color" in result
        assert "subject" not in result


class TestParseTemplates:
    def test_parses_five_templates(self):
        templates = _parse_templates(SAMPLE_MD)
        assert set(templates.keys()) == {"A", "B", "C", "D", "E"}

    def test_template_a_has_shared_and_variants(self):
        templates = _parse_templates(SAMPLE_MD)
        a = templates["A"]
        assert "shared" in a
        assert "4:3" in a
        assert "3:4" in a

    def test_template_a_shared_contains_subject_color_texture(self):
        templates = _parse_templates(SAMPLE_MD)
        shared = templates["A"]["shared"]
        assert "subject" in shared
        assert "color" in shared
        assert "texture" in shared

    def test_template_a_variant_43_contains_composition_typography(self):
        templates = _parse_templates(SAMPLE_MD)
        variant = templates["A"]["4:3"]
        assert "composition" in variant
        assert "typography" in variant

    def test_template_a_variant_34_contains_composition_typography(self):
        templates = _parse_templates(SAMPLE_MD)
        variant = templates["A"]["3:4"]
        assert "composition" in variant
        assert "typography" in variant

    def test_template_e_has_own_shared(self):
        templates = _parse_templates(SAMPLE_MD)
        shared = templates["E"]["shared"]
        assert "subject" in shared
        assert "color" in shared
        assert "texture" in shared

    def test_b_c_d_inherit_a_shared(self):
        templates = _parse_templates(SAMPLE_MD)
        a_shared = templates["A"]["shared"]
        for name in ["B", "C", "D"]:
            assert templates[name]["shared"] == a_shared

    def test_empty_string_returns_empty(self):
        templates = _parse_templates("")
        assert templates == {}


class TestTemplateCache:
    def test_cache_returns_same_object(self):
        import agents.prompt_generator as mod
        original_cache = mod._templates_cache
        try:
            mod._templates_cache = {"A": {"shared": {"subject": "cached"}}}
            with patch.object(mod.Path, "read_text") as mock_read:
                result = mod._load_templates_from_file()
                assert result is mod._templates_cache
                mock_read.assert_not_called()
        finally:
            mod._templates_cache = original_cache

    def test_cache_none_loads_from_file(self):
        import agents.prompt_generator as mod
        original_cache = mod._templates_cache
        try:
            mod._templates_cache = None
            with patch.object(mod, "REFERENCES_DIR", mod.Path("/fake")), \
                 patch.object(mod.Path, "exists", return_value=True), \
                 patch.object(mod.Path, "read_text", return_value=SAMPLE_MD):
                result = mod._load_templates_from_file()
                assert "A" in result
                assert mod._templates_cache is result
        finally:
            mod._templates_cache = original_cache


class TestRatioVariantMap:
    @pytest.mark.parametrize(
        "ratio,expected",
        [
            ("4:3", "4:3"),
            ("3:4", "3:4"),
            ("1:1", "4:3"),
            ("16:9", "4:3"),
        ],
    )
    def test_variant_mapping(self, ratio, expected):
        assert RATIO_VARIANT_MAP[ratio] == expected

    def test_unknown_ratio_defaults_to_43(self):
        assert RATIO_VARIANT_MAP.get("9:16", "4:3") == "4:3"


class TestSelectVariant:
    def test_ratio_43_selects_43_variant(self):
        state = _make_state(
            _template_data={
                "shared": {"subject": "s", "color": "c", "texture": "t"},
                "4:3": {"composition": "comp43", "typography": "typo43"},
                "3:4": {"composition": "comp34", "typography": "typo34"},
            }
        )
        result = select_variant(state)
        assert result["_variant_key"] == "4:3"
        assert result["_variant_modules"]["composition"] == "comp43"

    def test_ratio_34_selects_34_variant(self):
        state = _make_state(
            ratio="3:4",
            _template_data={
                "shared": {"subject": "s", "color": "c", "texture": "t"},
                "4:3": {"composition": "comp43", "typography": "typo43"},
                "3:4": {"composition": "comp34", "typography": "typo34"},
            },
        )
        result = select_variant(state)
        assert result["_variant_key"] == "3:4"
        assert result["_variant_modules"]["composition"] == "comp34"

    def test_ratio_11_selects_43_variant(self):
        state = _make_state(
            ratio="1:1",
            _template_data={
                "shared": {"subject": "s", "color": "c", "texture": "t"},
                "4:3": {"composition": "comp43", "typography": "typo43"},
                "3:4": {"composition": "comp34", "typography": "typo34"},
            },
        )
        result = select_variant(state)
        assert result["_variant_key"] == "4:3"

    def test_ratio_169_selects_43_variant(self):
        state = _make_state(
            ratio="16:9",
            _template_data={
                "shared": {"subject": "s", "color": "c", "texture": "t"},
                "4:3": {"composition": "comp43", "typography": "typo43"},
                "3:4": {"composition": "comp34", "typography": "typo34"},
            },
        )
        result = select_variant(state)
        assert result["_variant_key"] == "4:3"

    def test_shared_modules_extracted(self):
        state = _make_state(
            _template_data={
                "shared": {"subject": "s", "color": "c", "texture": "t"},
                "4:3": {"composition": "comp43", "typography": "typo43"},
            },
        )
        result = select_variant(state)
        assert result["_shared_modules"]["subject"] == "s"


class TestLoadTemplate:
    def test_loads_specified_template(self):
        templates = _parse_templates(SAMPLE_MD)
        state = _make_state(template="E")
        with patch("agents.prompt_generator._load_templates_from_file", return_value=templates):
            result = load_template(state)
            assert result["_template_data"]["shared"]["subject"] == "subject E shared {character_description}"

    def test_falls_back_to_template_a(self):
        templates = _parse_templates(SAMPLE_MD)
        state = _make_state(template="Z")
        with patch("agents.prompt_generator._load_templates_from_file", return_value=templates):
            result = load_template(state)
            assert "A" in templates
            assert result["_template_data"] == templates["A"]

    def test_exception_returns_empty_dict(self):
        state = _make_state(template="A")
        with patch("agents.prompt_generator._load_templates_from_file", side_effect=Exception("file not found")):
            result = load_template(state)
            assert result["_template_data"] == {}


class TestAssembleModules:
    @pytest.mark.asyncio
    async def test_llm_success_returns_all_six_modules(self):
        llm_response = '{"composition": "c", "style": "s", "subject": "su", "typography": "t", "color": "co", "texture": "te"}'
        state = _make_state(
            _variant_modules={"composition": "comp_tpl", "typography": "typo_tpl"},
            _shared_modules={"subject": "sub_tpl", "color": "color_tpl", "texture": "tex_tpl"},
            _variant_key="4:3",
        )
        with patch("agents.prompt_generator._call_llm", return_value=llm_response):
            result = await assemble_modules(state)
        modules = result["modules"]
        assert set(modules.keys()) == {"composition", "style", "subject", "typography", "color", "texture"}

    @pytest.mark.asyncio
    async def test_llm_success_modules_no_cross_contamination(self):
        llm_response = '{"composition": "comp only", "style": "style only", "subject": "sub only", "typography": "typo only", "color": "color only", "texture": "tex only"}'
        state = _make_state(
            _variant_modules={"composition": "comp_tpl", "typography": "typo_tpl"},
            _shared_modules={"subject": "sub_tpl", "color": "color_tpl", "texture": "tex_tpl"},
            _variant_key="4:3",
        )
        with patch("agents.prompt_generator._call_llm", return_value=llm_response):
            result = await assemble_modules(state)
        modules = result["modules"]
        assert "composition" not in modules["style"]
        assert "subject" not in modules["typography"]
        assert "color" not in modules["texture"]

    @pytest.mark.asyncio
    async def test_fallback_on_llm_exception(self):
        state = _make_state(
            _variant_modules={"composition": "comp {main_title}", "typography": "typo {main_title} {subtitle}"},
            _shared_modules={"subject": "[主体描述] sub", "color": "[背景色] bg", "texture": "[材质纹理] tex"},
            _variant_key="4:3",
        )
        with patch("agents.prompt_generator._call_llm", side_effect=Exception("LLM down")):
            result = await assemble_modules(state)
        modules = result["modules"]
        assert "AI技术" in modules["composition"]
        assert "AI技术" in modules["typography"]
        assert "机器人角色" in modules["subject"]
        assert modules["color"]
        assert modules["texture"]

    @pytest.mark.asyncio
    async def test_fallback_replaces_placeholders(self):
        state = _make_state(
            _variant_modules={"composition": "{main_title} layout", "typography": "{main_title} and {subtitle}"},
            _shared_modules={"subject": "[主体描述] here", "color": "[背景色] bg", "texture": "[材质纹理] tex"},
            _variant_key="4:3",
        )
        with patch("agents.prompt_generator._call_llm", side_effect=Exception("fail")):
            result = await assemble_modules(state)
        assert result["modules"]["composition"] == "AI技术 layout"
        assert "AI技术" in result["modules"]["typography"]
        assert "技术前沿" in result["modules"]["typography"]


class TestGenerateOutput:
    @pytest.mark.asyncio
    async def test_full_prompt_contains_all_modules(self):
        modules = {
            "composition": "comp content",
            "style": "style content",
            "subject": "subject content",
            "typography": "typo content",
            "color": "color content",
            "texture": "texture content",
        }
        state = _make_state(modules=modules)
        with patch("agents.prompt_generator._call_llm", return_value='{"simple_prompt": "simplified", "design_notes": "notes"}'):
            result = await generate_output(state)
        full = result["full_prompt"]
        assert "COMPOSITION:" in full
        assert "STYLE:" in full
        assert "SUBJECT:" in full
        assert "TYPOGRAPHY:" in full
        assert "COLOR:" in full
        assert "TEXTURE:" in full

    @pytest.mark.asyncio
    async def test_empty_modules_returns_empty_strings(self):
        state = _make_state(modules={})
        result = await generate_output(state)
        assert result["full_prompt"] == ""
        assert result["simple_prompt"] == ""
        assert result["design_notes"] == ""

    @pytest.mark.asyncio
    async def test_llm_fallback_uses_template_description(self):
        modules = {
            "composition": "c", "style": "s", "subject": "su",
            "typography": "t", "color": "co", "texture": "te",
        }
        state = _make_state(modules=modules, template="E")
        with patch("agents.prompt_generator._call_llm", side_effect=Exception("fail")):
            result = await generate_output(state)
        assert result["design_notes"] == TEMPLATE_DESCRIPTIONS["E"]

    @pytest.mark.asyncio
    async def test_simple_prompt_fallback_truncates(self):
        long_comp = "x" * 300
        modules = {
            "composition": long_comp, "style": "s", "subject": "su",
            "typography": "t", "color": "co", "texture": "te",
        }
        state = _make_state(modules=modules, template="A")
        with patch("agents.prompt_generator._call_llm", side_effect=Exception("fail")):
            result = await generate_output(state)
        assert len(result["simple_prompt"]) <= 200


class TestDesignParamMaps:
    @pytest.mark.parametrize(
        "key",
        ["dark_tech", "midnight_gold", "pure_white", "warm_orange", "forest_green",
         "sakura_pink", "vaporwave", "flame_red", "midnight_blue", "cyberpunk"],
    )
    def test_color_scheme_prompts_has_key(self, key):
        assert key in COLOR_SCHEME_PROMPTS
        assert len(COLOR_SCHEME_PROMPTS[key]) > 10

    @pytest.mark.parametrize(
        "key",
        ["gothic_bold", "serif", "sans_serif", "rounded", "script", "display"],
    )
    def test_typography_prompts_has_key(self, key):
        assert key in TYPOGRAPHY_PROMPTS
        assert len(TYPOGRAPHY_PROMPTS[key]) > 5

    @pytest.mark.parametrize(
        "key",
        ["pixel_grid", "subtle_grain", "paper_texture", "halftone", "noise_overlay",
         "vintage_worn", "glitch", "watercolor", "metallic", "frosted_glass"],
    )
    def test_texture_prompts_has_key(self, key):
        assert key in TEXTURE_PROMPTS
        assert len(TEXTURE_PROMPTS[key]) > 5

    def test_color_scheme_unknown_key_returns_key_itself(self):
        assert COLOR_SCHEME_PROMPTS.get("nonexistent", "nonexistent") == "nonexistent"

    def test_typography_unknown_key_returns_key_itself(self):
        assert TYPOGRAPHY_PROMPTS.get("nonexistent", "nonexistent") == "nonexistent"

    def test_texture_unknown_key_returns_key_itself(self):
        assert TEXTURE_PROMPTS.get("nonexistent", "nonexistent") == "nonexistent"

    def test_template_descriptions_has_five_entries(self):
        assert set(TEMPLATE_DESCRIPTIONS.keys()) == {"A", "B", "C", "D", "E"}


class TestAPIRoutes:
    @pytest.fixture
    def client(self):
        from fastapi.testclient import TestClient
        from main import app
        return TestClient(app)

    def test_generate_prompt_success(self, client):
        mock_result = {
            "full_prompt": "COMPOSITION:\nc\n\nSTYLE:\ns",
            "simple_prompt": "simplified",
            "modules": {"composition": "c", "style": "s", "subject": "su",
                        "typography": "t", "color": "co", "texture": "te"},
            "design_notes": "notes",
        }
        with patch("api.routes.run_prompt_generation", new_callable=AsyncMock, return_value=mock_result):
            response = client.post(
                "/api/generate-prompt",
                json={
                    "ratio": "4:3",
                    "primary_copy": "AI技术",
                    "secondary_copy": "技术前沿",
                    "template": "E",
                    "color_scheme": "dark_tech",
                    "typography": "gothic_bold",
                    "texture": "pixel_grid",
                    "subject_element": "机器人角色",
                },
            )
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "modules" in data["data"]

    def test_generate_prompt_missing_required_field(self, client):
        response = client.post(
            "/api/generate-prompt",
            json={
                "ratio": "4:3",
            },
        )
        assert response.status_code == 422

    def test_generate_prompt_value_error_returns_400(self, client):
        with patch("api.routes.run_prompt_generation", new_callable=AsyncMock) as mock:
            mock.side_effect = ValueError("LLM_API_KEY environment variable is not set")
            response = client.post(
                "/api/generate-prompt",
                json={
                    "ratio": "4:3",
                    "primary_copy": "AI技术",
                    "secondary_copy": "技术前沿",
                    "template": "E",
                    "color_scheme": "dark_tech",
                    "typography": "gothic_bold",
                    "texture": "pixel_grid",
                    "subject_element": "机器人角色",
                },
            )
            assert response.status_code == 400
            data = response.json()
            assert data["success"] is False
            assert data["error"]["code"] == "VALIDATION_FAILED"

    def test_generate_prompt_internal_error_returns_500(self, client):
        with patch("api.routes.run_prompt_generation", new_callable=AsyncMock) as mock:
            mock.side_effect = RuntimeError("unexpected")
            response = client.post(
                "/api/generate-prompt",
                json={
                    "ratio": "4:3",
                    "primary_copy": "AI技术",
                    "secondary_copy": "技术前沿",
                    "template": "E",
                    "color_scheme": "dark_tech",
                    "typography": "gothic_bold",
                    "texture": "pixel_grid",
                    "subject_element": "机器人角色",
                },
            )
            assert response.status_code == 500


class TestRunPromptGeneration:
    @pytest.mark.asyncio
    async def test_end_to_end_with_mocked_llm(self):
        templates = _parse_templates(SAMPLE_MD)
        assemble_response = '{"composition": "c", "style": "s", "subject": "su", "typography": "t", "color": "co", "texture": "te"}'
        output_response = '{"simple_prompt": "simple", "design_notes": "notes"}'
        with patch("agents.prompt_generator._load_templates_from_file", return_value=templates), \
             patch("agents.prompt_generator._call_llm", side_effect=[assemble_response, output_response]):
            result = await run_prompt_generation(
                ratio="4:3",
                primary_copy="AI技术",
                secondary_copy="技术前沿",
                template="A",
                color_scheme="dark_tech",
                typography="gothic_bold",
                texture="pixel_grid",
                subject_element="机器人角色",
            )
        assert "full_prompt" in result
        assert "simple_prompt" in result
        assert "modules" in result
        assert "design_notes" in result
        assert result["modules"]["composition"] == "c"

    @pytest.mark.asyncio
    async def test_end_to_end_34_ratio(self):
        templates = _parse_templates(SAMPLE_MD)
        assemble_response = '{"composition": "c34", "style": "s", "subject": "su", "typography": "t34", "color": "co", "texture": "te"}'
        output_response = '{"simple_prompt": "simple34", "design_notes": "notes34"}'
        with patch("agents.prompt_generator._load_templates_from_file", return_value=templates), \
             patch("agents.prompt_generator._call_llm", side_effect=[assemble_response, output_response]):
            result = await run_prompt_generation(
                ratio="3:4",
                primary_copy="AI技术",
                secondary_copy="技术前沿",
                template="E",
                color_scheme="cyberpunk",
                typography="display",
                texture="glitch",
                subject_element="赛博角色",
            )
        assert result["modules"]["composition"] == "c34"
