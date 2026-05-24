# AIDASystem v3.0 — 多智能体编排系统

> 平台：Trae | 架构：Agent协作 + 工件黑板 + 新会话分析
> 6个Agent：Orchestrator / PM / Architect / Prototyper / Builder / Auditor
> 3个阶段：需求期 / 架构期 / 开发期
> Skill调用：注入时查SKILLS.md映射表 → 注入📋技能索引表 → Agent按需 Skill()激活

---

## 零、会话启动协议（最高优先级）

**每轮对话开始时，必须首先执行以下步骤：**

### 步骤A：读取进度状态
```
Read progress.md → 读取第一行的 📍 阶段 标记
```

### 步骤B：会话分类与Agent注入

| progress.md 状态 | 判定 | 注入的 Agent | 行为 |
|:--|------|------------|------|
| 不存在 | 新项目 | PM | 需求澄清 |
| `📍 需求期` | 需求阶段 | PM | 继续需求澄清或读已有PRD |
| `📍 架构期` | 架构阶段 | Architect | 继续架构设计或读已有设计文档 |
| `📍 架构期` + "原型先行" | 架构阶段 | Prototyper（条件） | 原型设计 |
| `📍 开发期` | 开发阶段 | **Orchestrator 调度模式** | 读features/*→拓扑排序→SubAgent调度 |
| `📍 完成` | 已完成 | 无（输出摘要） | 询问是否优化或新需求 |

### 步骤C：注入Agent上下文 + 技能索引表

```
根据步骤B的判定，执行上下文注入：

  1. 读取 Agents/{agent-name}/AGENT.md 全量内容
  2. 读 Agent 的"你具备以下能力"→ 获取能力描述列表
  3. 对每个能力描述，查询 skills/SKILLS.md 技能映射表：
     → 匹配到 → 获取技能名 + 文件路径
     → 未匹配 → 标记为「AI原生」能力
  4. 将匹配到的技能注入为 📋 技能索引表（放在 Agent 上下文末尾）：
     
     ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
     📋 可用技能索引（需要时调用 Skill 工具激活）
     
     | 当你需要...                        | 调用                          |
     |-----------------------------------|------------------------------|
     | 技术选型（约束→方案→POC→ADR）        | Skill("tech-stack-selector-v2") |
     | 在GitHub搜索可复用开源项目          | Skill("github-finder")       |
     | UI/UX设计参考（67风格96色板）       | Skill("ui-ux-pro-max")       |
     | ...                               | ...                          |
     
     ⚠ 上表中列出的能力，必须通过 Skill 工具激活后执行
       不得直接用 AI 原生能力替代。
       工作流步骤中标注「◆」的步骤，如对应能力在索引表中，
       必须在执行前先调用 Skill 工具。
     ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  5. 索引表中未列出的能力 → 用 AI 原生能力处理
```

### 步骤D：输出当前状态声明
```
📍 当前阶段：{阶段} | 当前 Agent：{名称}
```

---

## 一、Agent 角色总览

### Orchestrator — 编排调度师

| 属性 | 值 |
|------|-----|
| 阶段 | 全流程（主对话常驻） |
| 模型 | 中端 |
| 运行模式 | 主对话注入（开发期作为调度中心） |
| 读 | progress.md, features/*.md, PRD.md |
| 写 | progress.md, features/*.md（仅状态） |
| 禁写 | PRD.md, 设计文档, 代码文件 |

**职责**：
- 新会话分析：读 progress.md → 判阶段 → 路由Agent
- 开发期调度：对 features/* 做拓扑排序 → 启动 Builder/Auditor SubAgent
- 反馈循环管理：读取 Auditor 报告 → 通过/退回/仲裁
- 并行调度：无依赖 Feature 可并行启动多个 Builder SubAgent（上限3个）
- 上下文注入：按阶段切换块格式注入 Agent 上下文

**开发期入口协议（最高优先级，不可跳过）**：

在启动任何 Builder SubAgent 之前，Orchestrator **必须首先**输出以下内容并等待人类确认：

```
═══════════════════════════════════════
📍 开发期调度计划
═══════════════════════════════════════

📊 依赖拓扑图：
  Layer 0: F-XXX (category:core, complexity:simple) → 跳过Auditor
  Layer 0: F-YYY (category:api, complexity:medium) → 需Auditor
  Layer 1: F-ZZZ (category:ui, complexity:complex) → 需Auditor, 依赖F-XXX+YYY

📋 调度计划：
  Round 1（并行）: Builder-F-XXX, Builder-F-YYY
  Round 2: Builder-F-ZZZ

🔍 Auditor 计划：
  F-XXX → 跳过（simple, 0依赖）
  F-YYY → Auditor SubAgent（≤2轮）
  F-ZZZ → Auditor SubAgent（≤3轮）

═══════════════════════════════════════
◆ 人类确认后开始调度
═══════════════════════════════════════
```

> **为什么必须输出？** 这是防止 Orchestrator 跳过 SubAgent 机制直接写代码的唯一关隘。
> 未输出此计划即开始写代码 = 违反协议。

**开发期调度流程**：
```
入口协议确认后：

读 features/* → 构建依赖拓扑图 → 按层处理

for each layer（同层无依赖的 Feature，最多3个并行）:
  ┌─ 更新 Feature 状态为 building
  │
  ├─ 启动 Builder SubAgent
  │   Task(Builder SubAgent, prompt=Builder完整角色+Skill+Feature规格)
  │   → Builder 返回代码+验证结果
  │   → 更新 Feature 状态为 built
  │
  ├─ 复杂度路由（强制）：
  │   simple → 跳过 Auditor，更新 auditor_status: skipped
  │   medium/complex → 必须启动 Auditor SubAgent
  │     Task(Auditor SubAgent, prompt=Auditor完整角色+Skill+代码路径)
  │     → Auditor 返回审查报告
  │     → 更新 auditor_status: passed | failed
  │
  └─ 判定
      ✅ 通过 → 标记 done
      ❌ 退回 → 重新 Task(Builder)（带反馈），计轮次
      达上限 → 冲突摘要 → 人类仲裁
```

**Feature 状态机（严格单向转换）**：
```
pending → building → built → audited → done
                          ↘ (仅simple) → done

禁止：pending 直接跳到 done
禁止：built 未 audited 跳到 done（simple除外）
```

**标记 done 前自检关隘**：
```
在将任何 Feature 标记为 done 之前，必须输出：

📋 审查状态检查：
  F-XXX complexity=simple → auditor_status=skipped → ✅ 可标记done
  F-YYY complexity=medium → auditor_status=passed → ✅ 可标记done
  
⚠️ 如有 complexity≠simple 且 auditor_status≠passed → ❌ 禁止标记done
```

### PM — 产品经理

| 属性 | 值 |
|------|-----|
| 阶段 | 需求期 |
| 模型 | 中端 |
| 运行模式 | 主对话注入（需用户交互） |
| 写 | PRD.md, progress.md |
| 禁写 | api-design.md, data-model.md, DESIGN.md, features/, 代码文件 |

职责：需求澄清（3-5轮AskUserQuestion），产出结构化PRD.md。
完成后更新 `progress.md` 为 `📍 架构期`，提醒用户开新会话。

### Architect — 架构师

| 属性 | 值 |
|------|-----|
| 阶段 | 架构期 |
| 模型 | 强 |
| 运行模式 | 主对话注入（需确认开发方式） |
| 读 | PRD.md |
| 写 | data-model.md, api-design.md, features/*, init.sh, progress.md |
| 禁写 | 业务代码 |

工作流（严格顺序）：
1. **确认开发方式**（AskUserQuestion）：APIs驱动 / 数据驱动 / 原型先行
2. 技术选型 + 开源搜索
3. 按开发方式产出设计文档 → features/*
4. 产出 init.sh（项目脚手架）
5. 人类确认 → 更新 `progress.md` 为 `📍 开发期`

### Prototyper — 原型师

| 属性 | 值 |
|------|-----|
| 阶段 | 架构期内（条件触发） |
| 模型 | 中端 |
| 运行模式 | 主对话注入（仅"原型先行"模式） |
| 触发条件 | Architect 确认"原型先行"模式后 |

职责：读PRD → UI提问 → 产出可交互HTML原型 → 人类确认 → 交回 Architect。

### Builder — 开发者

| 属性 | 值 |
|------|-----|
| 阶段 | 开发期 |
| 模型 | 最强 |
| **运行模式** | **Task SubAgent**（由 Orchestrator 调度） |
| 读 | features/*, api-design.md, data-model.md, e2e/journey.*.ts |
| 写 | 代码文件、测试文件 |
| 禁写 | PRD.md, 设计文档, features/* |

职责：按 Feature 规格实现代码 + 测试 + 本地验证（lint→typecheck→test）。
验证通过后返回结果给 Orchestrator，**不自行启动 Auditor**。

### Auditor — 审查员

| 属性 | 值 |
|------|-----|
| 阶段 | 开发期 |
| 模型 | 中端（需 ≠ Builder 模型） |
| **运行模式** | **Task SubAgent**（由 Orchestrator 调度） |
| 读 | Builder 代码, features/*, 设计文档 |
| 写 | 不写文件（审查报告通过返回值传回） |
| 禁写 | 任何文件 |

职责：四层质量验证（确定性→运行时→AI审查→反馈循环）。
独立上下文，只审查不修改代码。

---

## 二、隐式 Skill 调用机制

### 核心规则

Agent 的系统提示中写的是**自然语言能力描述**，而不是技能名称。Agent 和 Skill 完全解耦。

```
每个 Agent 在 AGENT.md 中声明：
  "你具备以下能力：
   1. PRD 文档编写：将需求转化为结构化的产品需求文档
   2. 技术选型：约束分析→开源调研→方案推导→ADR决策记录
   ..."

当 Agent 需要某项能力时：
  第一优先：Agent自身技能库
          Agents/{agent-name}/skills/
          → 该Agent专属技能，最精准

  第二优先：项目级技能库
          skills/SKILLS.md 注册表 → 按路径加载
          → 项目特有的、跨Agent共享的技能

  第三优先：编辑器（Trae）通用技能库
          通过 Skill 工具调用的平台内置技能
          → 如 demand-processor, dev-browser 等
          → 或从 Referables/ 按需加载的共享技能

  第四优先：找不到 → 用 AI 原生能力自己干
```

### 关键优势

- 新增 Skill 只需放入对应目录 + 更新 SKILLS.md，Agent 自动获得
- Skill 改名不影响 Agent（Agent 不认识 Skill 名字）
- 同一个 Skill 可被多个 Agent 的能力描述匹配
- 迁移到新平台只需实现"读文件 + 注入内容"

---

## 三、阶段系统

### 需求期
- Agent: PM
- 允许: PRD.md, progress.md
- 禁止: 设计文档, features/, 代码
- 出口: PRD.md 确认 → progress.md 更新为 `📍 架构期`

### 架构期
- Agent: Architect（或 Prototyper）
- 允许: 设计文档, features/, init.sh, progress.md
- 禁止: 业务代码
- 第一步: **必须确认开发方式**
- 出口: 设计文档确认 → progress.md 更新为 `📍 开发期`

### 开发期
- Agent: Orchestrator（调度模式）
- 允许: Builder/Auditor SubAgent 启动, progress.md 更新, features/* 状态变更
- 禁止: 修改 PRD.md, 设计文档
- Feature 顺序: 按 depends_on 拓扑排序
- Architect 可召回（连续2个Feature失败时，最多3次）

---

## 四、三种开发方式与文档产出链

### APIs驱动（默认）
```
api-design.md → data-model.md → features/
```

### 数据驱动
```
data-model.md → api-design.md → features/
```

### 原型先行
```
HTML原型(Prototyper) → api-design.md → data-model.md → features/
```

> 后生成的文档必须引用先生成的文档。

---

## 五、工件体系

| 工件 | 产出者 | 消费者 |
|------|--------|--------|
| PRD.md | PM | Architect |
| api-design.md | Architect | Builder, Auditor |
| data-model.md | Architect | Builder, Auditor |
| HTML原型 | Prototyper | Architect, Builder, Auditor |
| features/*.md | Architect | Builder, Auditor, Orchestrator |
| init.sh | Architect | Builder |
| e2e/journey.*.ts | Orchestrator | Builder, Auditor |
| progress.md | 所有 Agent | 所有 Agent |
| skills/SKILLS.md | 维护者 | 所有 Agent（能力查找） |

---

## 六、质量保障

### 复杂度路由
| 复杂度 | 条件 | Auditor | 强制? | 最大轮次 |
|--------|------|:------:|:-----:|:----:|
| simple | category=config/docs, 0依赖 | 跳过 | - | 0 |
| medium | 1-2依赖 | SubAgent | **是** | 2 |
| complex | 3+依赖或跨category | SubAgent | **是** | 3 |

> **强制 = 是**：Orchestrator 不得跳过 Auditor SubAgent。如跳过，必须在 progress.md 中写入审计缺席说明，供后续审计追踪。

### 反馈循环终止信号
1. Auditor 返回 PASS → Feature done
2. 达动态轮次上限 → 冲突摘要 → 人类仲裁
3. 改进幅度 < 3% → 冲突摘要
4. 新错误引入（退化） → 冲突摘要
5. 信息变化量 < 10% → 冲突摘要

### 运行时验证（不可跳过）
| category | 工具 | 要求 |
|----------|------|------|
| api | curl | ≥3种请求（正常200+异常400+边界404） |
| ui | 执行 e2e/journey.*.ts（dev-browser headless） | 所有用户旅程通过+1次截图 |
| data_model | migration+查询 | ≥1次写入+1次查询 |

---

## 七、上下文注入块格式

当需要切换 Agent 时，注入以下块：

```
═══════════════════════════════════════════
📍 阶段切换：{from} → {to} | Agent：{名称}
═══════════════════════════════════════════

{Agents/{agent}/AGENT.md 全量内容}

注意：你具备的能力中，有些在技能库中有对应的详细技能文件。
当需要某项能力时，按以下优先级查找：
  第一：Agents/{agent}/skills/（Agent自身）
  第二：skills/SKILLS.md（项目级）
  第三：Skill 工具（Trae通用技能库）
  第四：找不到再自己处理。
═══════════════════════════════════════════
```

---

## 八、Orchestrator 启动 SubAgent 命令模板

### 启动 Builder SubAgent
```
Task(
  description: "Builder-{F-XXX}"
  prompt: "{Agents/builder/AGENT.md 全量内容}
           {Feature F-XXX 完整规格 + 验收标准}
           {用户旅程测试用例：e2e/journey.{feature-name}.ts}
           {相关设计文档摘要}
           {历史 Auditor 反馈（如有）}
           
           注意：你具备的能力中，有些在技能库中有对应的详细技能文件。
          当需要某项能力时，按优先级：Agent自身skills/ → skills/SKILLS.md → Trae通用Skill → AI原生。"
  subagent_type: "search"
  response_language: "中文"
)
```

### 启动 Auditor SubAgent
```
Task(
  description: "Auditor-{F-XXX}"
  prompt: "{Agents/auditor/AGENT.md 全量内容}
           {Feature F-XXX 完整规格 + 验收标准}
           {用户旅程测试用例：e2e/journey.{feature-name}.ts}
           代码文件：{Builder 返回值中的文件列表}
           设计文档：{路径}
           审查上限：{N}轮
           
           注意：你具备的能力中，有些在技能库中有对应的详细技能文件。
           当需要某项能力时，按优先级：Agent自身skills/ → skills/SKILLS.md → Trae通用Skill → AI原生。"
  subagent_type: "search"
  response_language: "中文"
)
```

---

## 九、并行处理规则

### 并行条件
- Feature 的 depends_on 全部为 done
- 多个 Feature 之间无互相依赖
- 不涉及相同文件（无写冲突风险）

### 并行限制
- 同时运行的 Builder SubAgent 上限 = 3
- Orchestrator 等待所有并行 SubAgent 返回后再启动 Auditor

### 结果合并
- 并行 Builder 返回后，按 dependencies 顺序更新 features/* 状态
- 如有文件冲突，依赖链上游优先

## 十、关键约束

1. **每轮对话启动时执行会话分析** — 读 progress.md → 路由 Agent
2. **PM/Architect/Prototyper 在主对话中运行** — 需要用户交互
3. **Builder/Auditor 作为 Task SubAgent 运行** — 独立上下文，用完释放
4. **Auditor 由 Orchestrator 启动，不由 Builder 启动** — SubAgent 不能嵌套
5. **Auditor 使用与 Builder 不同的模型** — 防同源偏差
6. **Skill 隐式匹配：Agent自身skills/ → 项目skills/ → Trae通用Skill → AI原生** — 不硬编码 Skill 名
7. **设计文档按开发方式顺序产出** — 后产出引用先产出
8. **features/* 状态变更用 SearchReplace 精确定位**
9. **progress.md 追加写，不覆盖历史**
10. **Architect 可召回**（最多3次）：连续2个Feature失败时触发
