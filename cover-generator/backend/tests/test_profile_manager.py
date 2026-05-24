import json
import time
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from utils.profile_manager import (
    HistoryItem,
    ProfileMeta,
    UserProfile,
    _default_profile,
    load_profile,
    save_profile,
    update_profile,
)


@pytest.fixture
def profile_dir(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    profile_path = data_dir / "user-profile.json"
    with patch("utils.profile_manager._DATA_DIR", data_dir), patch(
        "utils.profile_manager._PROFILE_PATH", profile_path
    ), patch(
        "utils.profile_manager._FORGE_PROFILE_PATH",
        tmp_path / "forge" / "user-profile.json",
    ):
        yield data_dir, profile_path


class TestUserProfileModel:
    def test_default_profile(self):
        profile = _default_profile()
        assert profile.templates == {}
        assert profile.color_schemes == {}
        assert profile.content_types == {}
        assert profile.emotions == {}
        assert profile.history == []
        assert profile.meta.total_generations == 0
        assert profile.meta.created_at > 0

    def test_history_item_model(self):
        item = HistoryItem(
            timestamp=1000,
            ratio="4:3",
            template="E",
            color_scheme="dark_tech",
            content_type="tech",
            theme="AI",
            primary_copy="test",
        )
        assert item.template == "E"
        assert item.image_url is None

    def test_profile_serialization_roundtrip(self):
        profile = _default_profile()
        json_str = profile.model_dump_json()
        loaded = UserProfile.model_validate_json(json_str)
        assert loaded.meta.created_at == profile.meta.created_at
        assert loaded.templates == profile.templates


class TestLoadSaveProfile:
    def test_load_creates_default_when_no_file(self, profile_dir):
        profile = load_profile()
        assert profile.meta.total_generations == 0
        assert profile.templates == {}

    def test_save_and_load_roundtrip(self, profile_dir):
        profile = _default_profile()
        profile.templates["E"] = 3
        save_profile(profile)
        loaded = load_profile()
        assert loaded.templates["E"] == 3
        assert loaded.meta.updated_at > 0

    def test_load_corrupted_file_returns_default(self, profile_dir):
        _, profile_path = profile_dir
        profile_path.write_text("not valid json{{{", encoding="utf-8")
        profile = load_profile()
        assert profile.meta.total_generations == 0

    def test_save_creates_data_dir(self, tmp_path):
        data_dir = tmp_path / "nested" / "data"
        profile_path = data_dir / "user-profile.json"
        with patch("utils.profile_manager._DATA_DIR", data_dir), patch(
            "utils.profile_manager._PROFILE_PATH", profile_path
        ), patch(
            "utils.profile_manager._FORGE_PROFILE_PATH",
            tmp_path / "forge" / "user-profile.json",
        ):
            profile = _default_profile()
            save_profile(profile)
            assert profile_path.exists()


class TestUpdateProfile:
    def test_update_increments_stats(self, profile_dir):
        data = {
            "template": "E",
            "color_scheme": "dark_tech",
            "content_type": "tech",
            "emotion": "tech",
            "theme": "AI技术科普",
            "primary_copy": "AI会取代人类吗",
            "satisfied": True,
        }
        result = update_profile(data)
        assert result["total_generations"] == 1
        assert result["top_template"] == "E"
        assert result["top_color_scheme"] == "dark_tech"

    def test_update_accumulates_counts(self, profile_dir):
        data = {
            "template": "E",
            "color_scheme": "dark_tech",
            "content_type": "tech",
            "emotion": "tech",
            "theme": "AI",
            "primary_copy": "test",
            "satisfied": True,
        }
        update_profile(data)
        result = update_profile(data)
        assert result["total_generations"] == 2
        profile = load_profile()
        assert profile.templates["E"] == 2

    def test_update_adds_history_item(self, profile_dir):
        data = {
            "template": "A",
            "color_scheme": "warm_orange",
            "content_type": "story",
            "emotion": "warm",
            "theme": "故事",
            "primary_copy": "test",
            "satisfied": False,
        }
        update_profile(data)
        profile = load_profile()
        assert len(profile.history) == 1
        assert profile.history[0].template == "A"
        assert profile.history[0].color_scheme == "warm_orange"

    def test_history_capped_at_20(self, profile_dir):
        for i in range(25):
            update_profile({
                "template": "E",
                "color_scheme": "dark_tech",
                "content_type": "tech",
                "emotion": "tech",
                "theme": f"theme_{i}",
                "primary_copy": f"copy_{i}",
                "satisfied": True,
            })
        profile = load_profile()
        assert len(profile.history) == 20
        assert profile.history[0].theme == "theme_5"
        assert profile.history[-1].theme == "theme_24"

    def test_update_with_empty_fields(self, profile_dir):
        data = {
            "template": "",
            "color_scheme": "",
            "content_type": "",
            "emotion": "",
            "theme": "",
            "primary_copy": "",
            "satisfied": True,
        }
        result = update_profile(data)
        assert result["total_generations"] == 1
        profile = load_profile()
        assert profile.templates == {}
        assert profile.color_schemes == {}

    def test_top_template_and_color_scheme(self, profile_dir):
        update_profile({
            "template": "A",
            "color_scheme": "warm_orange",
            "content_type": "story",
            "emotion": "warm",
            "theme": "t1",
            "primary_copy": "c1",
            "satisfied": True,
        })
        update_profile({
            "template": "E",
            "color_scheme": "dark_tech",
            "content_type": "tech",
            "emotion": "tech",
            "theme": "t2",
            "primary_copy": "c2",
            "satisfied": True,
        })
        update_profile({
            "template": "E",
            "color_scheme": "dark_tech",
            "content_type": "tech",
            "emotion": "tech",
            "theme": "t3",
            "primary_copy": "c3",
            "satisfied": True,
        })
        update_profile({
            "template": "E",
            "color_scheme": "dark_tech",
            "content_type": "tech",
            "emotion": "tech",
            "theme": "t4",
            "primary_copy": "c4",
            "satisfied": True,
        })
        result = update_profile({
            "template": "A",
            "color_scheme": "warm_orange",
            "content_type": "story",
            "emotion": "warm",
            "theme": "t5",
            "primary_copy": "c5",
            "satisfied": True,
        })
        assert result["top_template"] == "E"
        assert result["top_color_scheme"] == "dark_tech"

    def test_update_persists_to_disk(self, profile_dir):
        _, profile_path = profile_dir
        update_profile({
            "template": "E",
            "color_scheme": "dark_tech",
            "content_type": "tech",
            "emotion": "tech",
            "theme": "AI",
            "primary_copy": "test",
            "satisfied": True,
        })
        assert profile_path.exists()
        raw = json.loads(profile_path.read_text(encoding="utf-8"))
        assert raw["meta"]["total_generations"] == 1
        assert raw["templates"]["E"] == 1


class TestSyncToForge:
    def test_sync_copies_to_forge_path(self, tmp_path):
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        profile_path = data_dir / "user-profile.json"
        forge_dir = tmp_path / "forge"
        forge_dir.mkdir()
        forge_path = forge_dir / "user-profile.json"

        with patch("utils.profile_manager._DATA_DIR", data_dir), patch(
            "utils.profile_manager._PROFILE_PATH", profile_path
        ), patch("utils.profile_manager._FORGE_PROFILE_PATH", forge_path):
            update_profile({
                "template": "E",
                "color_scheme": "dark_tech",
                "content_type": "tech",
                "emotion": "tech",
                "theme": "AI",
                "primary_copy": "test",
                "satisfied": True,
            })
            assert forge_path.exists()
            raw = json.loads(forge_path.read_text(encoding="utf-8"))
            assert raw["templates"]["E"] == 1

    def test_sync_no_error_when_forge_dir_missing(self, tmp_path):
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        profile_path = data_dir / "user-profile.json"
        forge_path = tmp_path / "nonexistent" / "user-profile.json"

        with patch("utils.profile_manager._DATA_DIR", data_dir), patch(
            "utils.profile_manager._PROFILE_PATH", profile_path
        ), patch("utils.profile_manager._FORGE_PROFILE_PATH", forge_path):
            result = update_profile({
                "template": "E",
                "color_scheme": "dark_tech",
                "content_type": "tech",
                "emotion": "tech",
                "theme": "AI",
                "primary_copy": "test",
                "satisfied": True,
            })
            assert result["total_generations"] == 1


class TestAPIRoutes:
    @pytest.fixture
    def client(self, profile_dir):
        from main import app
        return TestClient(app)

    def test_get_profile_returns_default(self, client):
        response = client.get("/api/profile")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "templates" in data["data"]
        assert "history" in data["data"]
        assert "meta" in data["data"]

    def test_update_profile_success(self, client):
        response = client.post(
            "/api/update-profile",
            json={
                "template": "E",
                "color_scheme": "dark_tech",
                "content_type": "tech",
                "emotion": "tech",
                "theme": "AI技术科普",
                "primary_copy": "AI会取代人类吗",
                "satisfied": True,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["total_generations"] >= 1
        assert data["data"]["top_template"] == "E"

    def test_update_then_get_profile(self, client):
        client.post(
            "/api/update-profile",
            json={
                "template": "A",
                "color_scheme": "warm_orange",
                "content_type": "story",
                "emotion": "warm",
                "theme": "故事",
                "primary_copy": "测试",
                "satisfied": True,
            },
        )
        response = client.get("/api/profile")
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["templates"]["A"] == 1
        assert data["data"]["color_schemes"]["warm_orange"] == 1
        assert len(data["data"]["history"]) >= 1

    def test_update_profile_missing_field_returns_422(self, client):
        response = client.post(
            "/api/update-profile",
            json={"template": "E"},
        )
        assert response.status_code == 422
