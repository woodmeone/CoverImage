# F-013: 完整流程集成

> 基于 PRD.md 主流程设计
> 预计工时：2小时

## 基本信息
- status: built
- category: ui
- priority: P0
- complexity: medium
- depends: [F-005, F-006, F-007, F-008, F-009, F-010, F-011]
- 审查上限: 2 轮
- auditor_status: pending
- auditor_rounds: 2
- auditor_summary: ""
- e2e_journeys: []

### 实现要点
- 串联所有组件的交互流程
- 状态机转换
- Loading 状态管理
- 错误处理和重试

### 完整流程
```
1. 用户选择比例 → 更新 ratio → 解锁文件上传
2. 用户上传文件 → 解析内容 → 调用 /api/analyze
3. 智能体1返回推荐 → 填充表单 → 用户可编辑
4. 用户点击生成 → 调用 /api/generate-prompt
5. 智能体2返回 Prompt → 调用 /api/generate-image
6. 生图API返回图片 → 显示预览
7. 用户满意 → 调用 /api/update-profile 更新飞轮
```

### 状态机
```
ratio_select → file_upload → parsing → recommending 
→ form_edit → generating → preview

异常分支：
parsing → error → file_upload（重试）
generating → error → form_edit（重试）
```

### 验收标准
- [ ] 完整流程可正常执行
- [ ] 状态转换正确
- [ ] Loading 状态正确显示
- [ ] 错误时可重试
- [ ] 生成成功后可预览和下载
- [ ] 满意后可更新飞轮学习

### 审查记录
| 轮次 | 日期 | 结果 | 摘要 |
|------|------|------|------|
| - | - | - | - |
