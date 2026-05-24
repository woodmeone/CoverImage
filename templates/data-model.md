# 数据模型设计

> 开发方式：{APIs驱动 | 数据驱动 | 原型先行}
> 本文档{先生成 / 基于 api-design.md 生成}，后续 api-design.md 和 features/ 基于此设计

---

## {表名} ({表注释})

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | UUID | PK | 主键 |
| {field} | {type} | {constraints} | {description} |
| created_at | timestamp | DEFAULT NOW() | |
| updated_at | timestamp | | |

---

## 索引设计

| 表 | 索引名 | 字段 | 类型 | 用途 |
|----|--------|------|------|------|
| {table} | idx_{name} | ({fields}) | BTREE | {查询场景} |

---

## 关系图

```
{表A} 1──N {表B} (FK: {字段})
{表B} N──1 {表C} (FK: {字段})
```
