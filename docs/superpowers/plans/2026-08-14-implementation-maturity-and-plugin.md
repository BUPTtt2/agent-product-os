# Implementation Maturity 与 Plugin Alpha Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 防止 Agent 产品因设计文档存在而跳过真实实现，并把仓库包装成可验证的 Codex Plugin Alpha。

**Architecture:** 在现有生命周期路由上增加正交的 Capability Maturity 维度，以 `PROJECT_STATE.md` 的 Implementation Coverage 作为项目级桥梁；扩展现有 Validator 做确定性自洽校验，不尝试静态理解任意业务代码。仓库根目录增加最小 Plugin manifest，继续只暴露一个完整生命周期 Skill。

**Tech Stack:** Markdown Skill、Python 3 标准库、`unittest`、Codex Plugin manifest。

## Global Constraints

- 保留所有现有 Lifecycle Route 和 Knowledge Base progressive disclosure。
- 文档最高只证明 `DOCUMENTED`。
- Validator 通过不等于业务、运行时、用户结果或 Gate `PASS`。
- Plugin Alpha 不增加 MCP、App、Hook、认证或外部写权限。
- 使用 TDD：每项行为先写失败测试并观察预期失败。

---

### Task 1: Maturity Contract RED Tests

**Files:**
- Modify: `tests/ship-agent-products/test_contract.py`
- Modify: `tests/ship-agent-products/test_validator.py`

**Interfaces:**
- Consumes: `validate_path(path) -> ValidationReport`
- Produces: 新诊断码 `PS_IMPLEMENTATION_COVERAGE_MISSING`、`PS_MATURITY_INVALID`、`PS_MATURITY_EVIDENCE`、`PS_MATURITY_GAP_STATUS`、`PS_MATURITY_GAP_NEXT`

- [x] **Step 1: 扩展完整 Project State fixture**

在 `complete_project_state()` 中增加：

```markdown
## Implementation Coverage
| Capability | 目标成熟度 | 当前成熟度 | 设计依据 | 实现证据 | 集成证据 | 运行证据 | 用户/生产结果 | 状态 | 下一差距 |
|---|---|---|---|---|---|---|---|---|---|
| 异常订单只读诊断 | RUNTIME_VERIFIED | RUNTIME_VERIFIED | docs/requirements.md | src/order_agent.py | evidence/integration.json | evidence/trace.json @ 2026-08-14 | N/A | READY | 进入代表性 Eval |
```

- [x] **Step 2: 写入成熟度失败测试**

覆盖：缺表、非法枚举、`IMPLEMENTED` 无实现证据、`RUNTIME_VERIFIED` 无运行证据、`USER_VERIFIED` 无用户结果、当前低于目标却标记 `READY`、差距没有下一动作。

- [x] **Step 3: 写入 Skill Contract 失败测试**

要求 `SKILL.md` 和 References 明确包含 `Implementation Coverage`、七级成熟度、文档不可跳级、下一项交付动作、外部责任动作。

- [x] **Step 4: 运行测试并确认 RED**

Run:

```bash
python3 -m unittest tests/ship-agent-products/test_validator.py tests/ship-agent-products/test_contract.py -v
```

Expected: 新增测试因缺少成熟度校验和 Skill Contract 文本而失败，旧测试保持通过。

### Task 2: Validator v0.2

**Files:**
- Modify: `skills/ship-agent-products/scripts/validate_agent_product.py`
- Test: `tests/ship-agent-products/test_validator.py`

**Interfaces:**
- Produces: `MATURITY_LEVELS: tuple[str, ...]`
- Produces: `validate_implementation_coverage(artifact: Artifact) -> list[Diagnostic]`
- Changes: `SCHEMA_VERSION = "0.2"`

- [x] **Step 1: 定义有序成熟度**

```python
MATURITY_LEVELS = (
    "ABSENT",
    "DOCUMENTED",
    "IMPLEMENTED",
    "INTEGRATED",
    "RUNTIME_VERIFIED",
    "USER_VERIFIED",
    "PRODUCTION_PROVEN",
)
```

- [x] **Step 2: 实现 Coverage 表识别与证据门禁**

使用现有 `table_for_section`、`cell_by_headers`、`is_meaningful`，按当前成熟度要求对应证据列；低于目标成熟度时要求状态为 `PARTIAL` 或 `BLOCKED` 且“下一差距”非空。

- [x] **Step 3: 将校验接入 Project State 流程**

Project State 缺少 Implementation Coverage 时返回 Error。成熟度证据错误为 Error；可定位性不足但字段有意义时沿用现有 Evidence policy。

- [x] **Step 4: 运行 Validator tests 并确认 GREEN**

Run:

```bash
python3 -m unittest tests/ship-agent-products/test_validator.py -v
```

Expected: 全部通过。

### Task 3: Skill 路由与输出 Contract

**Files:**
- Modify: `skills/ship-agent-products/SKILL.md`
- Modify: `skills/ship-agent-products/references/routing-table.md`
- Modify: `skills/ship-agent-products/references/evidence-and-gates.md`
- Modify: `skills/ship-agent-products/references/output-contract.md`
- Modify: `skills/ship-agent-products/assets/PROJECT_STATE.md`
- Modify: `skills/ship-agent-products/assets/ROUTING_REPORT.md`
- Modify: `skills/ship-agent-products/agents/openai.yaml`
- Test: `tests/ship-agent-products/test_contract.py`

**Interfaces:**
- Project State 新增 `目标交付级别` 与 `Implementation Coverage`
- Final Output 固定新增 `下一项交付动作`、`用户或外部责任动作`、`下一 Gate`

- [x] **Step 1: 在 SKILL.md 加入双维路由**

规定先识别目标交付级别，再建立 Capability Coverage；选择最早成熟度差距映射回 Lifecycle Route。无法访问代码或运行时时标记 `Unknown`，不能推断完成。

- [x] **Step 2: 更新 Evidence 与 Gate Policy**

明确文档、代码、集成、运行、用户和生产证据分别支持的最高成熟度；禁止由低级证据晋升到高级成熟度。

- [x] **Step 3: 更新模板**

在 `PROJECT_STATE.md` 增加 Coverage 表；在 `ROUTING_REPORT.md` 增加目标成熟度、当前差距、下一项交付动作和外部责任动作。

- [x] **Step 4: 更新最终输出 Recipe**

使用正向固定结构，不只添加禁止语句；`BLOCKED` 时仍必须给出授权范围内可继续的 Codex 动作。

- [x] **Step 5: 更新 UI Metadata**

保持 Skill 名称不变，更新 default prompt 以要求检查真实实现成熟度，short description 保持 25–64 字符。

- [x] **Step 6: 运行 Contract tests 和 Skill quick validation**

Run:

```bash
python3 tests/ship-agent-products/test_contract.py
python3 /Users/yegua/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/ship-agent-products
```

Expected: PASS。

### Task 4: Regression Cases

**Files:**
- Modify: `tests/ship-agent-products/cases.json`
- Modify: `tests/ship-agent-products/test_contract.py`

**Interfaces:**
- 每个 Case 增加 `target_maturity`、`observed_maturity`、`expected_route_reason`

- [x] **Step 1: 添加六个反例项目**

加入 design-only、mock-only、integrated-not-run、runtime-not-user-verified、demo-without-eval、production-doc-without-outcome。

- [x] **Step 2: 校验反例映射**

Contract test 必须证明每个 maturity 值合法，且设计完成但目标需要运行时的项目期望 Route 为 `implement-with-coding-agent`。

- [x] **Step 3: 运行全部 Skill tests**

Run:

```bash
python3 -m unittest discover -s tests/ship-agent-products -p 'test_*.py' -v
```

Expected: 全部通过。

### Task 5: Repository Plugin Alpha

**Files:**
- Create: `.codex-plugin/plugin.json`
- Modify: `07-ecosystem/02-skill-evolution-roadmap.md`

**Interfaces:**
- Plugin name: `agent-product-os`
- Plugin skill: `skills/ship-agent-products`
- No `apps`, `mcpServers`, `hooks` or authentication fields

- [x] **Step 1: 用 plugin-creator 生成临时标准 scaffold**

Run:

```bash
task_plugin_tmp=$(mktemp -d /private/tmp/agent-product-os-plugin.XXXXXX)
python3 /Users/yegua/.codex/skills/.system/plugin-creator/scripts/create_basic_plugin.py agent-product-os --path "$task_plugin_tmp"
```

将生成的规范 manifest 以 First-Time 形式写入仓库根目录，不保留临时文件。

- [x] **Step 2: 更新演进路线**

把 Stage 2 标记为已完成、Stage 3 标记为进行中、Stage 4 标记为 Plugin Alpha；明确尚未达到 Team Plugin / v1.0。

- [x] **Step 3: 验证 Plugin**

Run:

```bash
python3 /Users/yegua/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py .
```

Expected: PASS。

### Task 6: Installed Skill Sync 与全量验证

**Files:**
- Sync: `skills/ship-agent-products/` → `/Users/yegua/.agents/skills/ship-agent-products/`

**Interfaces:**
- Installed Skill 内容与仓库 Skill 内容一致

- [x] **Step 1: 同步 Skill 文件**

只复制仓库 Skill 的 `SKILL.md`、`agents/`、`assets/`、`references/`、`scripts/`；不复制测试、知识库或项目数据。

- [x] **Step 2: 校验安装副本**

Run:

```bash
python3 /Users/yegua/.codex/skills/.system/skill-creator/scripts/quick_validate.py /Users/yegua/.agents/skills/ship-agent-products
```

Expected: PASS。

- [x] **Step 3: 全量测试与差异检查**

Run:

```bash
python3 -m unittest discover -s tests/ship-agent-products -p 'test_*.py' -v
diff -rq skills/ship-agent-products /Users/yegua/.agents/skills/ship-agent-products
/Users/yegua/miniconda3/bin/git diff --check
```

Expected: tests PASS、Skill 副本无差异、Git diff 无空白错误。

- [x] **Step 4: 提交并推送**

Run:

```bash
/Users/yegua/miniconda3/bin/git add .codex-plugin skills tests 07-ecosystem docs/superpowers
/Users/yegua/miniconda3/bin/git commit -m "feat: gate lifecycle routing on implementation maturity"
/Users/yegua/miniconda3/bin/git push origin main
```

Expected: GitHub `BUPTtt2/agent-product-os` 获得 Plugin Alpha 和成熟度门禁。
