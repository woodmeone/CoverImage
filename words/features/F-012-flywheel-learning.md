# F-012: 飞轮学习系统

> 基于 cover-prompt-forge SKILL.md + data-model.md 设计
> 预计工时：2小时

## 基本信息
- status: done
- category: api
- priority: P1
- complexity: medium
- depends: [F-002, F-007, F-008]
- 审查上限: 2 轮
- auditor_status: passed
- auditor_rounds: 11
- auditor_summary: "PASS - 0阻断0重要，3条建议（ratio字段缺失/satisfied未存储/同步非原子）"
- e2e_journeys: []

### 实现要点
- 用户档案存储（JSON 文件）
- 使用统计更新
- 历史记录管理
- 同步到 cover-prompt-forge/assets/user-profile.json

### 数据结构
```python
class UserProfile(BaseModel):
    templates: Dict[str, int] = {}      # 模板使用次数
    color_schemes: Dict[str, int] = {}  # 配色使用次数
    content_types: Dict[str, int] = {}  # 内容类型统计
    emotions: Dict[str, int] = {}       # 情感调性统计
    history: List[HistoryItem] = []     # 历史记录（最近20条）
    meta: dict                          # 元数据
```

### 更新逻辑
```python
def update_profile(data: dict):
    profile = load_profile()
    
    # 更新统计
    profile.templates[data.template] += 1
    profile.color_schemes[data.color_scheme] += 1
    profile.content_types[data.content_type] += 1
    profile.meta.total_generations += 1
    
    # 添加历史记录
    profile.history.append(HistoryItem(...))
    if len(profile.history) > 20:
        profile.history = profile.history[-20:]
    
    save_profile(profile)
```

### 验收标准
- [ ] 用户档案可正确读取和保存
- [ ] 使用统计正确更新
- [ ] 历史记录最多保留 20 条
- [ ] 同步到 cover-prompt-forge/assets/user-profile.json
- [ ] API 接口 POST /api/update-profile 可调用
- [ ] API 接口 GET /api/profile 可调用

### 审查记录
| 轮次 | 日期 | 结果 | 摘要 |
|------|------|------|------|
| 1 | 2026-05-23 | PASS | 0阻断0重要，3建议：①UpdateProfileRequest缺ratio字段②satisfied未存储③同步非原子 |
