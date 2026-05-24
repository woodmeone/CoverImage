# SKILLS.md — 技能库注册表

> 能力描述 → 技能文件的映射表。
>
> 当 Agent 的"你具备以下能力"中某项需要在技能库中找详细指导时，查此表。
> 找不到 → Agent 用自身 AI 能力处理。

---

## 技能库三级体系

```
┌────────────────────────────────────────────────┐
│  第一优先：Agent自身技能库                        │
│  Agents/{agent-name}/skills/                    │
│  → 该Agent专属技能，最精准                       │
├────────────────────────────────────────────────┤
│  第二优先：项目级技能库                           │
│  skills/SKILLS.md 注册表 → 按路径加载            │
│  → 项目特有的、跨Agent共享的技能                  │
├────────────────────────────────────────────────┤
│  第三优先：编辑器（Trae）通用技能库                │
│  通过 Skill 工具调用的平台内置技能                │
│  → demand-processor, dev-browser 等             │
│  → 或从 Referables/ 加载的共享技能               │
├────────────────────────────────────────────────┤
│  第四优先：找不到 → AI 原生能力处理               │
└────────────────────────────────────────────────┘
```

### 技能库分类

| 技能库 | 位置 | 说明 |
|--------|------|------|
| Agent自身技能库 | `Agents/{agent}/skills/` | 6个Agent各自专属，部署时随Agents/一起复制 |
| 项目级技能库 | `skills/SKILLS.md`（本文件） | 跨Agent共享的注册表，部署时单独复制 |
| 编辑器通用技能库 | Trae `Skill` 工具 + `skills/` 共享技能 | 平台内置 + skills/ui-ux-pro-max, skills/dev-browser 等 |

---

## 技能清单

| 能力描述（Agent 提示词中的说法） | 技能名 | 技能文件路径 |
|------|--------|------|
| PRD 文档编写 | pm-prd-writer | Agents/pm/skills/pm-prd-writer/SKILL.md |
| 需求评审 | pm-review-board | Agents/pm/skills/pm-review-board/SKILL.md |
| 需求优先级排序 | pm-prioritization-engine | Agents/pm/skills/pm-prioritization-engine/SKILL.md |
| 竞品分析 | pm-competitor-deconstructor | Agents/pm/skills/pm-competitor-deconstructor/SKILL.md |
| 交互式需求梳理 | demand-processor | 平台内置 Skill |
| 技术选型 | tech-stack-selector | Agents/architect/skills/tech-stack-selector/SKILL.md |
| 开源方案搜索 | github-finder | Agents/architect/skills/github-finder/SKILL.md |
| UI/UX 设计参考 | ui-ux-pro-max | skills/ui-ux-pro-max/SKILL.md |
| 截图转原型 | pm-image2proto | Agents/prototyper/skills/pm-image2proto/SKILL.md |
| 网址转原型 | pm-url2proto | Agents/prototyper/skills/pm-url2proto/SKILL.md |
| 草图转设计稿 | pm-image2pencil | Agents/prototyper/skills/pm-image2pencil/SKILL.md |
| Feature 实现 | feature-implementer | Agents/builder/skills/feature-implementer/SKILL.md |
| 测试覆盖分析 | analyzing-test-coverage | skills/analyzing-test-coverage/SKILL.md |
| 代码审查 | code-auditor | Agents/auditor/skills/code-auditor/SKILL.md |
| 浏览器自动化测试 | dev-browser | skills/dev-browser/SKILL.md |
| 阶段路由、会话分类、子Agent调度等 | orchestrator | Agents/orchestrator/skills/orchestrator/SKILL.md |

---

## 技能参考文件

部分技能的子文件夹中有更多指导文件：

| 技能 | 参考文件 |
|------|---------|
| pm-prd-writer | references/prd-template.md — PRD 完整模板 |
| pm-review-board | references/review-checklist.md — 评审检查清单 |
| pm-prioritization-engine | references/scoring-models.md + kano-analysis.md |
| pm-competitor-deconstructor | references/analysis-framework.md + data-sources.md |
| tech-stack-selector | references/comparison-dimensions.md + poc-guide.md + output-templates.md |
| github-finder | references/github_search.md — 搜索策略 |
| pm-image2proto | references/design_system.json + learning_log.jsonl |
| pm-url2proto | references/project-scaffold.md + extraction-scripts.md |
| pm-image2pencil | references/design-doc-template.md + intake-checklist.md |
| feature-implementer | references/code-style-guide.md + test-templates.md |
| code-auditor | references/anti-patterns.md + audit-checklist.md |
| orchestrator | references/artifact-formats.md + state-machine.md |

---

## 新增技能

1. 在 `Agents/{agent}/skills/{技能名}/` 下放 `SKILL.md` + 可选 `references/`
2. 在上面的"技能清单"表中加一行
3. 在对应 Agent 的 AGENT.md 的"你具备以下能力"中加一项描述
