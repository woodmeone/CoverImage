# F-003: 前端基础框架

> 基于 api-design.md + PRD.md 设计
> 预计工时：1小时

## 基本信息
- status: pending
- category: ui
- priority: P0
- complexity: simple
- depends: [F-001]
- 审查上限: 2 轮
- auditor_status: pending
- auditor_rounds: 0
- auditor_summary: ""
- e2e_journeys: []

### 实现要点
- HTML 页面骨架（左右布局）
- CSS 变量定义（浅色极简风）
- 状态管理模块（app.js）
- API 调用封装（api.js）
- Toast 提示组件

### 界面结构
```
index.html
├── Header（Logo + 标题 + API配置入口）
├── Main Content
│   ├── 左侧控制面板（460px）
│   │   ├── 比例选择器
│   │   ├── 文件上传区
│   │   ├── 文案编辑区
│   │   ├── 风格选择区
│   │   └── 操作按钮区
│   └── 右侧预览面板（flex 1）
└── Footer（状态信息）
```

### CSS 变量（浅色极简风）
```css
:root {
  --bg-primary: #ffffff;
  --bg-secondary: #f5f5f7;
  --text-primary: #1d1d1f;
  --text-secondary: #86868b;
  --accent: #007aff;
  --border: #e5e5e5;
  --shadow: rgba(0, 0, 0, 0.1);
}
```

### 验收标准
- [ ] 页面布局符合设计（左右布局，460px控制面板）
- [ ] CSS 变量定义完整
- [ ] 状态管理模块可读写 AppState
- [ ] API 调用封装支持错误处理
- [ ] Toast 提示可显示成功/错误消息

### 审查记录
| 轮次 | 日期 | 结果 | 摘要 |
|------|------|------|------|
| - | - | - | - |
