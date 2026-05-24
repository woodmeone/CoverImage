import pytest
from unittest.mock import AsyncMock, patch

from agents.analyzer import (
    recommend_params,
    parse_content,
    classify_content,
    detect_emotion,
    AnalyzerState,
    TEMPLATE_MAP,
    COLOR_SCHEME_MAP,
    TYPOGRAPHY_MAP,
    TEXTURE_MAP,
    SUBJECT_MAP,
)


def _make_state(**overrides) -> AnalyzerState:
    base: AnalyzerState = {
        "content": "test content",
        "file_type": "text",
        "ratio": "4:3",
        "theme": None,
        "content_type": None,
        "emotion": None,
        "keywords": [],
        "recommendation": None,
    }
    base.update(overrides)
    return base


class TestRecommendParams:
    @pytest.mark.parametrize(
        "content_type,expected_template",
        [
            ("tech", "E"),
            ("knowledge", "A"),
            ("opinion", "C"),
            ("vlog", "B"),
            ("story", "A"),
            ("product", "A"),
        ],
    )
    def test_template_mapping(self, content_type, expected_template):
        state = _make_state(content_type=content_type, emotion="professional")
        result = recommend_params(state)
        assert result["recommendation"]["template"] == expected_template

    @pytest.mark.parametrize(
        "emotion,expected_color",
        [
            ("tech", "dark_tech"),
            ("professional", "midnight_gold"),
            ("warm", "warm_orange"),
            ("playful", "sakura_pink"),
            ("mysterious", "midnight_blue"),
            ("retro", "vintage_paper"),
        ],
    )
    def test_color_scheme_by_emotion(self, emotion, expected_color):
        state = _make_state(content_type="knowledge", emotion=emotion)
        result = recommend_params(state)
        assert result["recommendation"]["color_scheme"] == expected_color

    def test_product_type_uses_pure_white(self):
        state = _make_state(content_type="product", emotion="professional")
        result = recommend_params(state)
        assert result["recommendation"]["color_scheme"] == "pure_white"

    def test_product_type_overrides_any_emotion(self):
        for emotion in COLOR_SCHEME_MAP:
            state = _make_state(content_type="product", emotion=emotion)
            result = recommend_params(state)
            assert result["recommendation"]["color_scheme"] == "pure_white"

    @pytest.mark.parametrize(
        "emotion,expected_typography",
        [
            ("tech", "gothic_bold"),
            ("professional", "sans_serif"),
            ("warm", "rounded"),
            ("playful", "rounded"),
            ("mysterious", "serif"),
            ("retro", "serif"),
        ],
    )
    def test_typography_mapping(self, emotion, expected_typography):
        state = _make_state(content_type="knowledge", emotion=emotion)
        result = recommend_params(state)
        assert result["recommendation"]["typography"] == expected_typography

    @pytest.mark.parametrize(
        "emotion,expected_texture",
        [
            ("tech", "pixel_grid"),
            ("professional", "subtle_grain"),
            ("warm", "paper_texture"),
            ("playful", "halftone"),
            ("mysterious", "noise_overlay"),
            ("retro", "vintage_worn"),
        ],
    )
    def test_texture_mapping(self, emotion, expected_texture):
        state = _make_state(content_type="knowledge", emotion=emotion)
        result = recommend_params(state)
        assert result["recommendation"]["texture"] == expected_texture

    @pytest.mark.parametrize(
        "content_type,expected_subject",
        [
            ("tech", "机器人角色，科技感"),
            ("knowledge", "学者形象，书卷气息"),
            ("opinion", "演讲者，自信表达"),
            ("vlog", "生活场景，温暖氛围"),
            ("story", "故事主角，情感叙事"),
            ("product", "产品特写，精致展示"),
        ],
    )
    def test_subject_mapping(self, content_type, expected_subject):
        state = _make_state(content_type=content_type, emotion="professional")
        result = recommend_params(state)
        assert result["recommendation"]["subject_element"] == expected_subject

    def test_primary_copy_from_theme(self):
        state = _make_state(content_type="knowledge", emotion="professional", theme="AI技术")
        result = recommend_params(state)
        assert result["recommendation"]["primary_copy"] == "AI技术"

    def test_primary_copy_truncated(self):
        state = _make_state(content_type="knowledge", emotion="professional", theme="很长的主题超过八个字")
        result = recommend_params(state)
        assert len(result["recommendation"]["primary_copy"]) <= 8

    def test_primary_copy_from_keywords(self):
        state = _make_state(content_type="knowledge", emotion="professional", theme="", keywords=["Python"])
        result = recommend_params(state)
        assert result["recommendation"]["primary_copy"] == "Python"

    def test_primary_copy_default(self):
        state = _make_state(content_type="knowledge", emotion="professional", theme="", keywords=[])
        result = recommend_params(state)
        assert result["recommendation"]["primary_copy"] == "精彩内容"


class TestLLMFallback:
    @pytest.mark.asyncio
    async def test_parse_content_fallback_on_exception(self):
        with patch("agents.analyzer._call_llm", side_effect=Exception("LLM down")):
            state = _make_state(content="some content here")
            result = await parse_content(state)
            assert result["theme"] == ""
            assert result["keywords"] == ["some", "content", "here"]

    @pytest.mark.asyncio
    async def test_classify_content_fallback_on_exception(self):
        with patch("agents.analyzer._call_llm", side_effect=Exception("LLM down")):
            state = _make_state(content="some content")
            result = await classify_content(state)
            assert result["content_type"] == "knowledge"

    @pytest.mark.asyncio
    async def test_detect_emotion_fallback_on_exception(self):
        with patch("agents.analyzer._call_llm", side_effect=Exception("LLM down")):
            state = _make_state(content="some content")
            result = await detect_emotion(state)
            assert result["emotion"] == "professional"

    @pytest.mark.asyncio
    async def test_classify_content_invalid_response(self):
        with patch("agents.analyzer._call_llm", return_value="invalid_type"):
            state = _make_state(content="some content")
            result = await classify_content(state)
            assert result["content_type"] == "knowledge"

    @pytest.mark.asyncio
    async def test_detect_emotion_invalid_response(self):
        with patch("agents.analyzer._call_llm", return_value="invalid_emotion"):
            state = _make_state(content="some content")
            result = await detect_emotion(state)
            assert result["emotion"] == "professional"

    @pytest.mark.asyncio
    async def test_parse_content_json_decode_error(self):
        with patch("agents.analyzer._call_llm", return_value="not json at all"):
            state = _make_state(content="some content here")
            result = await parse_content(state)
            assert result["theme"] == ""
            assert result["keywords"] == ["some", "content", "here"]

    @pytest.mark.asyncio
    async def test_parse_content_key_error(self):
        with patch("agents.analyzer._call_llm", return_value='{"wrong_key": "value"}'):
            state = _make_state(content="some content here")
            result = await parse_content(state)
            assert result["theme"] == ""
            assert result["keywords"] == ["some", "content", "here"]


class TestAPIRoutes:
    @pytest.fixture
    def client(self):
        from fastapi.testclient import TestClient
        from main import app
        return TestClient(app)

    def test_analyze_success(self, client):
        with patch("api.routes.run_analysis", new_callable=AsyncMock) as mock:
            mock.return_value = {
                "parsed": {
                    "theme": "AI技术",
                    "content_type": "tech",
                    "emotion": "tech",
                    "keywords": ["AI"],
                },
                "recommendation": {
                    "primary_copy": "AI技术",
                    "secondary_copy": "技术前沿·AI技术",
                    "template": "E",
                    "color_scheme": "dark_tech",
                    "typography": "gothic_bold",
                    "texture": "pixel_grid",
                    "subject_element": "机器人角色，科技感",
                },
            }
            response = client.post(
                "/api/analyze",
                json={
                    "content": "AI技术内容",
                    "file_type": "text",
                    "ratio": "4:3",
                },
            )
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["data"]["recommendation"]["template"] == "E"

    def test_analyze_value_error_returns_400(self, client):
        with patch("api.routes.run_analysis", new_callable=AsyncMock) as mock:
            mock.side_effect = ValueError("LLM_API_KEY environment variable is not set")
            response = client.post(
                "/api/analyze",
                json={
                    "content": "test",
                    "file_type": "text",
                    "ratio": "4:3",
                },
            )
            assert response.status_code == 400
            data = response.json()
            assert data["success"] is False
            assert data["error"]["code"] == "PARSE_FAILED"

    def test_analyze_internal_error_returns_500(self, client):
        with patch("api.routes.run_analysis", new_callable=AsyncMock) as mock:
            mock.side_effect = RuntimeError("unexpected")
            response = client.post(
                "/api/analyze",
                json={
                    "content": "test",
                    "file_type": "text",
                    "ratio": "4:3",
                },
            )
            assert response.status_code == 500
