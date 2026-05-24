# F-010: 生图API对接

> 基于 api-design.md + unified_studio.html 参考
> 预计工时：2小时

## 基本信息
- status: built
- category: api
- priority: P0
- complexity: medium
- depends: [F-002, F-008]
- 审查上限: 2 轮
- auditor_status: passed
- auditor_rounds: 0
- auditor_summary: ""
- e2e_journeys: []

### 实现要点
- 参考 unified_studio.html 的 API 调用方式
- 支持 OpenAI 兼容接口
- 比例到尺寸映射
- 错误处理和超时

### API 调用
```python
# backend/api/image_api.py

async def generate_image(prompt: str, ratio: str, config: ApiConfig) -> dict:
    size = RATIO_TO_SIZE[ratio]  # 比例映射到尺寸
    
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(
            f"{config.base_url}/v1/images/generations",
            headers={"Authorization": f"Bearer {config.api_key}"},
            json={
                "prompt": prompt,
                "model": config.model or "dall-e-3",
                "n": 1,
                "size": size,
                "response_format": "url"
            }
        )
    return response.json()
```

### 比例到尺寸映射
| 比例 | size 参数 |
|------|----------|
| 4:3 | 1024x768 |
| 3:4 | 768x1024 |
| 1:1 | 1024x1024 |
| 16:9 | 1024x576 |

### 错误处理
| 错误码 | 说明 |
|--------|------|
| API_KEY_INVALID | API密钥无效 |
| API_URL_INVALID | API地址无效 |
| API_REQUEST_FAILED | 请求失败 |
| API_TIMEOUT | 请求超时（60秒） |

### 验收标准
- [ ] API 调用方式参考 unified_studio.html
- [ ] 比例到尺寸映射正确
- [ ] 错误处理完整
- [ ] 超时设置正确（60秒）
- [ ] API 接口 POST /api/generate-image 可调用

### 审查记录
| 轮次 | 日期 | 结果 | 摘要 |
|------|------|------|------|
| - | - | - | - |
