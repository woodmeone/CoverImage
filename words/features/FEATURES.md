# 封面生成器 Feature 拆分

> 基于 data-model.md + api-design.md 拆分
> 开发方式：APIs驱动

---

## 依赖拓扑图

```
Layer 0（无依赖，可并行）:
  F-001 (category:config, complexity:simple) → 跳过Auditor
  F-002 (category:ui, complexity:simple) → 跳过Auditor
  F-003 (category:ui, complexity:simple) → 跳过Auditor
  F-004 (category:api, complexity:medium) → 需Auditor
  F-005 (category:api, complexity:simple) → 跳过Auditor

Layer 1（依赖 Layer 0）:
  F-006 (category:api, complexity:complex) → 需Auditor, 依赖F-004+F-005
  F-007 (category:ui, complexity:medium) → 需Auditor, 依赖F-002

Layer 2（依赖 Layer 1）:
  F-008 (category:api, complexity:complex) → 需Auditor, 依赖F-005
  F-009 (category:api, complexity:medium) → 需Auditor, 依赖F-005

Layer 3（依赖 Layer 2）:
  F-010 (category:ui, complexity:simple) → 跳过Auditor
  F-011 (category:ui, complexity:simple) → 跳过Auditor

Layer 4（依赖 Layer 3）:
  F-012 (category:ui, complexity:complex) → 需Auditor, 依赖F-001~F-011
```

---

## 调度计划

```
Round 1（并行）: F-001, F-002, F-003, F-005
Round 2: F-004
Round 3（并行）: F-006, F-007
Round 4（并行）: F-008, F-009
Round 5（并行）: F-010, F-011
Round 6: F-012
```
