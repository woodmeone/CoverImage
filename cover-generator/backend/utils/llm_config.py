import json
import os
from pathlib import Path
from typing import Optional
from pydantic import BaseModel

CONFIG_FILE = Path(__file__).parent.parent / "data" / "llm_config.json"

class LLMConfig(BaseModel):
    llm_base_url: str = "https://api.openai.com/v1"
    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"

def _ensure_config_dir():
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)

def load_llm_config() -> LLMConfig:
    env_api_key = os.getenv("LLM_API_KEY", "")
    env_base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    env_model = os.getenv("LLM_MODEL", "gpt-4o-mini")
    
    if env_api_key:
        return LLMConfig(
            llm_base_url=env_base_url,
            llm_api_key=env_api_key,
            llm_model=env_model
        )
    
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return LLMConfig(**data)
        except:
            pass
    
    return LLMConfig()

def save_llm_config(config: LLMConfig) -> bool:
    _ensure_config_dir()
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config.model_dump(), f, indent=2, ensure_ascii=False)
        return True
    except:
        return False

def get_llm_config() -> dict:
    config = load_llm_config()
    return {
        "base_url": config.llm_base_url,
        "api_key": config.llm_api_key,
        "model": config.llm_model
    }
