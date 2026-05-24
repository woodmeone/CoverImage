import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional

from agents.analyzer import run_analysis
from agents.prompt_generator import run_prompt_generation
from api.image_api import ImageApiError, generate_image
from utils.file_parser import detect_file_type
from utils.llm_config import save_llm_config, LLMConfig
from utils.profile_manager import async_load_profile, async_update_profile

logger = logging.getLogger(__name__)

router = APIRouter()


class AnalyzeRequest(BaseModel):
    content: str
    file_name: Optional[str] = None
    file_type: Optional[str] = "text"
    ratio: str


class AnalyzeResponse(BaseModel):
    success: bool
    data: Optional[dict] = None
    error: Optional[dict] = None


class GeneratePromptRequest(BaseModel):
    ratio: str
    primary_copy: str
    secondary_copy: Optional[str] = ""
    template: str
    color_scheme: str
    typography: str
    texture: str
    subject_element: Optional[str] = ""


class GenerateImageRequest(BaseModel):
    prompt: str
    ratio: str
    api_config: Optional[dict] = None


class UpdateProfileRequest(BaseModel):
    template: str
    color_scheme: str
    content_type: str
    emotion: str
    theme: str
    primary_copy: str
    satisfied: bool


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest) -> AnalyzeResponse:
    try:
        file_type = req.file_type or "text"

        if req.file_name:
            detected = detect_file_type(req.file_name)
            if detected:
                file_type = detected

        result = await run_analysis(
            content=req.content,
            file_type=file_type,
            ratio=req.ratio,
        )

        return AnalyzeResponse(success=True, data=result)
    except ValueError as e:
        logger.warning("Analyze validation error: %s", e)
        return JSONResponse(
            status_code=400,
            content=AnalyzeResponse(
                success=False,
                error={"code": "PARSE_FAILED", "message": str(e)},
            ).model_dump(),
        )
    except Exception as e:
        logger.error("Analyze failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-prompt")
async def generate_prompt(req: GeneratePromptRequest) -> dict:
    try:
        result = await run_prompt_generation(
            ratio=req.ratio,
            primary_copy=req.primary_copy,
            secondary_copy=req.secondary_copy or "",
            template=req.template,
            color_scheme=req.color_scheme,
            typography=req.typography,
            texture=req.texture,
            subject_element=req.subject_element or "",
        )

        return {"success": True, "data": result}
    except ValueError as e:
        logger.warning("Generate prompt validation error: %s", e)
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "error": {"code": "VALIDATION_FAILED", "message": str(e)},
            },
        )
    except Exception as e:
        logger.error("Generate prompt failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-image")
async def generate_image_endpoint(req: GenerateImageRequest) -> dict:
    try:
        result = await generate_image(
            prompt=req.prompt,
            ratio=req.ratio,
            api_config=req.api_config,
        )
        return {"success": True, "data": result}
    except ImageApiError as e:
        logger.warning("Generate image error: %s (%s)", e.code, e.message)
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "error": {"code": e.code, "message": e.message},
            },
        )
    except Exception as e:
        logger.error("Generate image failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/update-profile")
async def update_profile(req: UpdateProfileRequest) -> dict:
    try:
        result = await async_update_profile(req.model_dump())
        return {"success": True, "data": result}
    except Exception as e:
        logger.error("Update profile failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/profile")
async def get_profile() -> dict:
    try:
        profile = await async_load_profile()
        return {
            "success": True,
            "data": {
                "templates": profile.templates,
                "color_schemes": profile.color_schemes,
                "content_types": profile.content_types,
                "emotions": profile.emotions,
                "history": [item.model_dump() for item in profile.history],
                "meta": profile.meta.model_dump(),
            },
        }
    except Exception as e:
        logger.error("Get profile failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


class ConfigRequest(BaseModel):
    llm_base_url: str = "https://api.openai.com/v1"
    llm_api_key: str
    llm_model: str = "gpt-4o-mini"


@router.post("/config")
async def save_config(req: ConfigRequest) -> dict:
    try:
        config = LLMConfig(
            llm_base_url=req.llm_base_url,
            llm_api_key=req.llm_api_key,
            llm_model=req.llm_model,
        )
        success = save_llm_config(config)
        if success:
            return {"success": True, "message": "配置已保存"}
        else:
            raise HTTPException(status_code=500, detail="保存配置失败")
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Save config failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
