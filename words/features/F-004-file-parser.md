# F-004: 文件解析器

> 基于 api-design.md + data-model.md 设计
> 预计工时：1小时

## 基本信息
- status: done
- category: api
- priority: P0
- complexity: simple
- depends: [F-002]
- 审查上限: 2 轮
- auditor_status: skipped
- auditor_rounds: 0
- auditor_summary: ""
- e2e_journeys: []

### 实现要点
- 支持格式：.md / .txt / .ass / .srt
- 文件大小校验（≤10MB）
- ASS/SRT 字幕格式解析
- 返回纯文本内容

### 解析逻辑
```python
# backend/utils/file_parser.py

SUPPORTED_EXTENSIONS = {'.md', '.txt', '.ass', '.srt'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

def parse_file(content: bytes, filename: str) -> dict:
    ext = Path(filename).suffix.lower()
    
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported format: {ext}")
    
    if len(content) > MAX_FILE_SIZE:
        raise ValueError("File too large")
    
    if ext == '.ass':
        return parse_ass(content)
    elif ext == '.srt':
        return parse_srt(content)
    else:
        return content.decode('utf-8')
```

### 验收标准
- [ ] 支持 .md / .txt 直接读取文本
- [ ] 支持 .ass 字幕格式解析（提取文本行）
- [ ] 支持 .srt 字幕格式解析（提取文本行）
- [ ] 文件大小超过 10MB 时返回错误
- [ ] 不支持的格式返回错误

### 审查记录
| 轮次 | 日期 | 结果 | 摘要 |
|------|------|------|------|
| - | - | - | - |
