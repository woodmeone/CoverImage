# F-009: 表单编辑组件

> 基于 PRD.md 3.4节设计
> 预计工时：2小时

## 基本信息
- status: done
- category: ui
- priority: P0
- complexity: medium
- depends: [F-003, F-007]
- 审查上限: 2 轮
- auditor_status: pending
- auditor_rounds: 0
- auditor_summary: ""
- e2e_journeys: []

### 实现要点
- 文案编辑区：一级文案（≤8字）、二级文案（≤20字）
- 风格选择区：模板、配色、字体、材质下拉选择
- 主体元素输入框
- 所有字段可编辑
- 实时校验

### 表单字段
| 字段 | 类型 | 必填 | 校验规则 |
|------|------|------|---------|
| primary_copy | 文本输入 | 是 | ≤8字 |
| secondary_copy | 文本输入 | 是 | ≤20字 |
| template | 下拉选择 | 是 | A/B/C/D/E |
| color_scheme | 下拉选择 | 是 | 配色方案列表 |
| typography | 下拉选择 | 是 | 字体风格列表 |
| texture | 下拉选择 | 是 | 材质纹理列表 |
| subject_element | 文本输入 | 是 | ≤50字 |

### 下拉选项数据源
- template: 从 cover-prompt-forge/references/templates.md 读取
- color_scheme: 从 cover-prompt-forge/references/color-schemes.md 读取
- typography: 从 cover-prompt-forge/references/typography-guide.md 读取
- texture: 从 cover-prompt-forge/references/texture-effects.md 读取

### 验收标准
- [ ] 所有字段正确显示推荐值
- [ ] 所有字段可编辑
- [ ] 文案字数校验正确，超长显示提示
- [ ] 下拉选项数据正确
- [ ] 修改后更新 AppState.form

### 审查记录
| 轮次 | 日期 | 结果 | 摘要 |
|------|------|------|------|
| - | - | - | - |
