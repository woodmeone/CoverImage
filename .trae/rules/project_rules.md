# AIDASystem v3.0 — 项目规则

## 核心约束

### Agent体系
- 6个Agent：Orchestrator / PM / Architect / Prototyper / Builder / Auditor
- Agent角色定义、权限矩阵、工作流见 `AGENTS.md`
- Builder和Auditor必须用不同模型（防同源偏差）
- Agent Skill调用：技能索引表中列出的能力 → Skill工具激活 → 按SKILL.md指导执行；未列入索引表的能力 → AI原生
- **Skill强制调用铁律**：启动时注入的📋技能索引表中列出的能力，执行前必须先调用 Skill 工具激活完整 SKILL.md，不得跳过 Skill 直接用 AI 原生能力替代。违者视为协议违规

### 阶段门禁
- 需求期：只能写 PRD.md + progress.md
- 架构期：可以写设计文档 + features/，不能写业务代码
- 开发期：Orchestrator调度 Builder/Auditor SubAgent

### 工件写入规则
- progress.md：追加写，不覆盖历史
- features/：SearchReplace 精确定位，不重写整个文件
- 设计文档：架构期创建后，开发期只读

### 质量保障
- 确定性验证（lint/typecheck/test）失败不计入反馈轮次
- 简单Feature（config/docs, 0依赖）跳过Auditor
- 复杂Feature最多3轮反馈，5个终止信号
- api/ui类Feature运行时验证不可跳过

## 禁止事项
- Auditor 不得修改代码
- Builder 不得修改设计文档或 features/
- 开发期不得修改 PRD.md
- Mock数据仅限测试环境
- 禁止 Hardcode Skill 名称（用能力标识匹配）
