import asyncio
import json
import logging
import shutil
import threading
import time
from pathlib import Path
from typing import Dict, List, Optional

from pydantic import BaseModel

logger = logging.getLogger(__name__)

_BACKEND_DIR = Path(__file__).resolve().parent.parent
_DATA_DIR = _BACKEND_DIR / "data"
_PROFILE_PATH = _DATA_DIR / "user-profile.json"
_FORGE_PROFILE_PATH = (
    _BACKEND_DIR.parent.parent / "cover-prompt-forge" / "assets" / "user-profile.json"
)

_MAX_HISTORY = 20

_file_lock = threading.Lock()


class HistoryItem(BaseModel):
    timestamp: int
    ratio: str = ""
    template: str
    color_scheme: str
    content_type: str
    theme: str
    primary_copy: str
    image_url: Optional[str] = None


class ProfileMeta(BaseModel):
    created_at: int = 0
    updated_at: int = 0
    total_generations: int = 0


class UserProfile(BaseModel):
    templates: Dict[str, int] = {}
    color_schemes: Dict[str, int] = {}
    content_types: Dict[str, int] = {}
    emotions: Dict[str, int] = {}
    history: List[HistoryItem] = []
    meta: ProfileMeta = ProfileMeta()


def _default_profile() -> UserProfile:
    now = int(time.time())
    return UserProfile(meta=ProfileMeta(created_at=now, updated_at=now))


def _read_profile_from_disk() -> UserProfile:
    if _PROFILE_PATH.exists():
        try:
            raw = json.loads(_PROFILE_PATH.read_text(encoding="utf-8"))
            return UserProfile.model_validate(raw)
        except (json.JSONDecodeError, ValueError) as e:
            logger.warning("Profile file corrupted, creating new: %s", e)
    return _default_profile()


def _write_profile_to_disk(profile: UserProfile) -> None:
    _DATA_DIR.mkdir(parents=True, exist_ok=True)
    _PROFILE_PATH.write_text(
        profile.model_dump_json(indent=2), encoding="utf-8"
    )


def _sync_to_forge(profile: UserProfile) -> None:
    if _FORGE_PROFILE_PATH.parent.exists():
        try:
            shutil.copy2(str(_PROFILE_PATH), str(_FORGE_PROFILE_PATH))
        except OSError as e:
            logger.warning("Failed to sync profile to forge: %s", e)


def load_profile() -> UserProfile:
    with _file_lock:
        return _read_profile_from_disk()


def save_profile(profile: UserProfile) -> None:
    with _file_lock:
        profile.meta.updated_at = int(time.time())
        _write_profile_to_disk(profile)
        _sync_to_forge(profile)


def update_profile(data: dict) -> dict:
    with _file_lock:
        profile = _read_profile_from_disk()

        template = data.get("template", "")
        color_scheme = data.get("color_scheme", "")
        content_type = data.get("content_type", "")
        emotion = data.get("emotion", "")
        theme = data.get("theme", "")
        primary_copy = data.get("primary_copy", "")
        satisfied = data.get("satisfied", False)

        if template:
            profile.templates[template] = profile.templates.get(template, 0) + 1
        if color_scheme:
            profile.color_schemes[color_scheme] = profile.color_schemes.get(color_scheme, 0) + 1
        if content_type:
            profile.content_types[content_type] = profile.content_types.get(content_type, 0) + 1
        if emotion:
            profile.emotions[emotion] = profile.emotions.get(emotion, 0) + 1

        profile.meta.total_generations += 1

        history_item = HistoryItem(
            timestamp=int(time.time()),
            ratio=data.get("ratio", ""),
            template=template,
            color_scheme=color_scheme,
            content_type=content_type,
            theme=theme,
            primary_copy=primary_copy,
        )
        profile.history.append(history_item)

        if len(profile.history) > _MAX_HISTORY:
            profile.history = profile.history[-_MAX_HISTORY:]

        profile.meta.updated_at = int(time.time())
        _write_profile_to_disk(profile)
        _sync_to_forge(profile)

    top_template = ""
    if profile.templates:
        top_template = max(profile.templates, key=profile.templates.get)  # type: ignore[arg-type]

    top_color_scheme = ""
    if profile.color_schemes:
        top_color_scheme = max(profile.color_schemes, key=profile.color_schemes.get)  # type: ignore[arg-type]

    return {
        "total_generations": profile.meta.total_generations,
        "top_template": top_template,
        "top_color_scheme": top_color_scheme,
    }


async def async_load_profile() -> UserProfile:
    return await asyncio.to_thread(load_profile)


async def async_update_profile(data: dict) -> dict:
    return await asyncio.to_thread(update_profile, data)
