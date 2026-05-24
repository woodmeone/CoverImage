# 项目脚手架

> 基于 data-model.md + api-design.md 拆分
> 每个Feature 1-2小时可完成

## F-001: 项目脚手架搭建
- status: done
- category: config
- priority: P0
- complexity: simple
- depends: []
- 审查上限: 1 轮
- auditor_status: skipped
- auditor_rounds: 0
- auditor_summary: ""
- e2e_journeys: []

### 实现要点
- 创建 cover-generator/ 目录结构
- 创建 index.html 主页面骨架
- 创建 styles/main.css 基础样式
- 创建 js/ 目录结构
- 配置 CSS 变量（配色、字体、间距）

### 目录结构
```
cover-generator/
├── index.html              # 主页面
├── styles/
│   └── main.css            # 样式文件
├── js/
│   ├── app.js              # 主应用入口
│   ├── state.js            # 状态管理
│   ├── agents/
│   │   ├── analyzer.js     # 智能体1
│   │   └── prompt-generator.js  # 智能体2
│   ├── api/
│   │   └── image-api.js    # 生图API
│   ├── components/
│   │   ├── ratio-selector.js
│   │   ├── file-uploader.js
│   │   ├── form-editor.js
│   │   ├── preview-panel.js
│   │   └── api-config.js
│   └── utils/
│       ├── file-parser.js
│       └── storage.js
└── assets/
    └── icons/              # 图标资源
```

### 验收标准
- [ ] 目录结构创建完成
- [ ] index.html 包含基础HTML结构
- [ ] main.css 包含CSS变量定义
- [ ] 所有JS文件创建占位

### 审查记录
| 轮次 | 日期 | 结果 | 摘要 |
|------|------|------|------|
| - | - | - | - |
