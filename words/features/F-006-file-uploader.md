# F-006: 文件上传组件

> 基于 PRD.md 3.2节设计
> 预计工时：1小时

## 基本信息
- status: done
- category: ui
- priority: P0
- complexity: medium
- depends: [F-003, F-005]
- 审查上限: 2 轮
- auditor_status: pending
- auditor_rounds: 2
- auditor_summary: ""
- e2e_journeys: []

### 实现要点
- 文件选择按钮（支持拖拽）
- 文本粘贴区域
- 格式校验（.md/.txt/.ass/.srt）
- 大小校验（≤10MB）
- 上传成功显示文件名

### 支持格式
| 扩展名 | 类型 | 说明 |
|--------|------|------|
| .md | script | Markdown 脚本 |
| .txt | script/text | 纯文本 |
| .ass | subtitle | ASS 字幕 |
| .srt | subtitle | SRT 字幕 |

### 交互逻辑
```
用户上传/粘贴 → 格式校验 → 大小校验
  ├─ 通过 → 读取内容 → 更新 AppState.file → 触发解析
  └─ 不通过 → 显示错误提示
```

### 验收标准
- [ ] 支持文件选择和拖拽上传
- [ ] 支持直接粘贴文本
- [ ] 格式校验正确，不支持的格式提示错误
- [ ] 大小超过 10MB 提示错误
- [ ] 上传成功显示文件名和大小

### 审查记录
| 轮次 | 日期 | 结果 | 摘要 |
|------|------|------|------|
| - | - | - | - |
