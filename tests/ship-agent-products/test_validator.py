#!/usr/bin/env python3
import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = ROOT / "skills" / "ship-agent-products" / "scripts" / "validate_agent_product.py"
SPEC = importlib.util.spec_from_file_location("validate_agent_product", MODULE_PATH)
validator = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = validator
SPEC.loader.exec_module(validator)


def complete_project_state() -> str:
    return """# PROJECT_STATE

## Snapshot
- 项目目标：验证订单异常处理
- 目标用户与核心任务：运营人员处理异常订单
- 当前生命周期阶段：Implementation
- 目标交付级别：内部试用
- 当前 Gate：Implementation
- 当前 Gate 状态：CONDITIONAL
- 更新时间与核验人：2026-08-14 / owner
- 权威需求 / 设计 / Contract：docs/requirements.md

## 已证实事实
| Current Fact | 当前证据 | 核验时间 | 易变性 |
|---|---|---|---|
| 核心流程可在本地运行 | tests/e2e.log | 2026-08-14 | 高 |

## 历史证据
| Historical Evidence | 原核验时间 | 为什么需要重验 |
|---|---|---|
| 旧版本构建通过 | 2026-08-12 | 代码已变化 |

## 未验证假设
| 假设或 Unknown | 决策风险 | 最小验证动作 | Owner |
|---|---|---|---|
| 生产数据覆盖充分 | 高 | 读取匿名样本 | 产品负责人 |

## Implementation Coverage
| Capability | 目标成熟度 | 当前成熟度 | 设计依据 | 实现证据 | 集成证据 | 运行证据 | 用户/生产结果 | 状态 | 下一差距 |
|---|---|---|---|---|---|---|---|---|---|
| 异常订单只读诊断 | RUNTIME_VERIFIED | RUNTIME_VERIFIED | docs/requirements.md | src/order_agent.py | evidence/integration.json | evidence/trace.json @ 2026-08-14 | N/A | READY | 进入代表性 Eval |

## Current Design
- Capability Boundary：仅处理可回滚订单
- Agent / Workflow：单 Agent
- Multi-Agent Decision：Single Agent
- Data Sources：匿名测试数据
- Tool 与权限：只读查询
- Context / State / Memory：任务级 State
- Framework：framework-neutral

## Current Evidence
- 可运行入口：scripts/run-demo.sh
- 核心业务闭环：evidence/browser-flow.md
- Tests / Build：evidence/tests.txt
- Eval：evidence/eval.json
- Trace / Observability：evidence/trace.json
- Git / Release / Deployment：commit:abc123

## Open Risks
| 风险 | 严重度 | 当前处理 | 阻塞 Gate | 禁止动作 |
|---|---|---|---|---|
| 生产权限未验证 | 高 | 保持只读 | Production Learning | 生产写入 |

## Decisions Needed
| 决策 | 决策人 | 截止条件 | 未决时不能做什么 |
|---|---|---|---|
| 是否进入灰度 | 发布负责人 | Eval 达标 | 发布 |

## 下一条最短验证路径
1. 在匿名样本上运行 Eval。

## 新对话启动提示
> 读取当前证据，并重新核验易变事实后再判断 Gate。
"""


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, relative: str, text: str) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def codes(self, report):
        return {diagnostic.code for diagnostic in report.diagnostics}

    def test_complete_project_state_has_no_errors(self):
        self.write("PROJECT_STATE.md", complete_project_state())

        report = validator.validate_path(self.root)

        self.assertEqual(report.summary["recognized_artifacts"], 1)
        self.assertEqual(report.summary["errors"], 0)

    def test_current_fact_requires_evidence_and_check_time(self):
        text = complete_project_state().replace(
            "| 核心流程可在本地运行 | tests/e2e.log | 2026-08-14 | 高 |",
            "| 核心流程可在本地运行 | | | 高 |",
        )
        self.write("PROJECT_STATE.md", text)

        report = validator.validate_path(self.root)

        self.assertIn("PS_FACT_EVIDENCE", self.codes(report))
        self.assertIn("PS_FACT_CHECKED_AT", self.codes(report))

    def test_project_state_requires_implementation_coverage(self):
        text = complete_project_state().replace(
            """## Implementation Coverage
| Capability | 目标成熟度 | 当前成熟度 | 设计依据 | 实现证据 | 集成证据 | 运行证据 | 用户/生产结果 | 状态 | 下一差距 |
|---|---|---|---|---|---|---|---|---|---|
| 异常订单只读诊断 | RUNTIME_VERIFIED | RUNTIME_VERIFIED | docs/requirements.md | src/order_agent.py | evidence/integration.json | evidence/trace.json @ 2026-08-14 | N/A | READY | 进入代表性 Eval |

""",
            "",
        )
        self.write("PROJECT_STATE.md", text)

        report = validator.validate_path(self.root)

        self.assertIn("PS_IMPLEMENTATION_COVERAGE_MISSING", self.codes(report))

    def test_implementation_coverage_rejects_unknown_maturity(self):
        text = complete_project_state().replace(
            "| 异常订单只读诊断 | RUNTIME_VERIFIED | RUNTIME_VERIFIED |",
            "| 异常订单只读诊断 | MAGIC | COMPLETE |",
        )
        self.write("PROJECT_STATE.md", text)

        report = validator.validate_path(self.root)

        self.assertIn("PS_MATURITY_INVALID", self.codes(report))

    def test_implemented_capability_requires_implementation_evidence(self):
        text = complete_project_state().replace("| src/order_agent.py |", "| |")
        self.write("PROJECT_STATE.md", text)

        report = validator.validate_path(self.root)

        self.assertIn("PS_MATURITY_EVIDENCE", self.codes(report))

    def test_runtime_verified_capability_requires_runtime_evidence(self):
        text = complete_project_state().replace("| evidence/trace.json @ 2026-08-14 |", "| |")
        self.write("PROJECT_STATE.md", text)

        report = validator.validate_path(self.root)

        self.assertIn("PS_MATURITY_EVIDENCE", self.codes(report))

    def test_integrated_capability_requires_integration_evidence(self):
        text = complete_project_state().replace("| evidence/integration.json |", "| |")
        self.write("PROJECT_STATE.md", text)

        report = validator.validate_path(self.root)

        self.assertIn("PS_MATURITY_EVIDENCE", self.codes(report))

    def test_user_verified_capability_requires_user_outcome(self):
        text = complete_project_state().replace(
            "| RUNTIME_VERIFIED | RUNTIME_VERIFIED |",
            "| USER_VERIFIED | USER_VERIFIED |",
        ).replace("| N/A | READY |", "| | READY |")
        self.write("PROJECT_STATE.md", text)

        report = validator.validate_path(self.root)

        self.assertIn("PS_MATURITY_EVIDENCE", self.codes(report))

    def test_maturity_gap_cannot_be_marked_ready(self):
        text = complete_project_state().replace(
            "| RUNTIME_VERIFIED | RUNTIME_VERIFIED |",
            "| USER_VERIFIED | RUNTIME_VERIFIED |",
        )
        self.write("PROJECT_STATE.md", text)

        report = validator.validate_path(self.root)

        self.assertIn("PS_MATURITY_GAP_STATUS", self.codes(report))

    def test_maturity_gap_requires_next_delivery_action(self):
        text = complete_project_state().replace(
            "| RUNTIME_VERIFIED | RUNTIME_VERIFIED | docs/requirements.md | src/order_agent.py | evidence/integration.json | evidence/trace.json @ 2026-08-14 | N/A | READY | 进入代表性 Eval |",
            "| USER_VERIFIED | RUNTIME_VERIFIED | docs/requirements.md | src/order_agent.py | evidence/integration.json | evidence/trace.json @ 2026-08-14 | N/A | PARTIAL | |",
        )
        self.write("PROJECT_STATE.md", text)

        report = validator.validate_path(self.root)

        self.assertIn("PS_MATURITY_GAP_NEXT", self.codes(report))

    def test_historical_only_pass_is_warning_and_strict_failure(self):
        text = complete_project_state().replace("CONDITIONAL", "PASS", 1).replace(
            "| 核心流程可在本地运行 | tests/e2e.log | 2026-08-14 | 高 |",
            "| | | | |",
        )
        path = self.write("PROJECT_STATE.md", text)

        report = validator.validate_path(path)

        diagnostic = next(item for item in report.diagnostics if item.code == "PS_PASS_HISTORICAL_ONLY")
        self.assertEqual(diagnostic.severity, "warning")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(validator.main([str(path)]), 0)
            self.assertEqual(validator.main([str(path), "--strict"]), 1)

    def test_project_state_reports_incomplete_risk_and_missing_next_path(self):
        text = complete_project_state().replace(
            "| 生产权限未验证 | 高 | 保持只读 | Production Learning | 生产写入 |",
            "| 生产权限未验证 | | | | 生产写入 |",
        ).replace("1. 在匿名样本上运行 Eval。", "1.")
        self.write("PROJECT_STATE.md", text)

        report = validator.validate_path(self.root)

        self.assertIn("PS_RISK_INCOMPLETE", self.codes(report))
        self.assertIn("PS_NEXT_PATH", self.codes(report))

    def test_unlocatable_current_evidence_is_warning(self):
        text = complete_project_state().replace("evidence/tests.txt", "通过")
        self.write("PROJECT_STATE.md", text)

        report = validator.validate_path(self.root)

        self.assertIn("PS_UNLOCATABLE_EVIDENCE", self.codes(report))

    def test_invalid_gate_status_is_error(self):
        text = complete_project_state().replace("CONDITIONAL", "MAYBE", 1)
        self.write("PROJECT_STATE.md", text)

        report = validator.validate_path(self.root)

        self.assertIn("PS_GATE_STATUS_INVALID", self.codes(report))

    def test_missing_local_markdown_link_is_warning(self):
        text = complete_project_state().replace(
            "docs/requirements.md",
            "[requirements](docs/missing-requirements.md)",
        )
        self.write("PROJECT_STATE.md", text)

        report = validator.validate_path(self.root)

        self.assertIn("DOC_LOCAL_LINK_MISSING", self.codes(report))

    def test_directory_scan_rejects_linked_markdown(self):
        project = self.root / "project"
        project.mkdir()
        external = self.write("outside/PROJECT_STATE.md", complete_project_state())
        (project / "PROJECT_STATE.md").symlink_to(external)

        with self.assertRaisesRegex(validator.ValidationInputError, "symbolic link"):
            validator.validate_path(project)

    def test_explicit_linked_markdown_target_is_rejected(self):
        external = self.write("outside/PROJECT_STATE.md", complete_project_state())
        linked = self.root / "linked-state.md"
        linked.symlink_to(external)

        with self.assertRaisesRegex(validator.ValidationInputError, "symbolic link"):
            validator.validate_path(linked)

    def test_local_markdown_link_outside_validation_root_is_rejected(self):
        project = self.root / "project"
        project.mkdir()
        self.write("outside.md", "# outside\n")
        (project / "PROJECT_STATE.md").write_text(
            complete_project_state().replace(
                "docs/requirements.md",
                "[requirements](../outside.md)",
            ),
            encoding="utf-8",
        )

        report = validator.validate_path(project)

        self.assertIn("DOC_LOCAL_LINK_OUTSIDE_TARGET", self.codes(report))

    def test_release_gate_reports_missing_local_contract_evidence(self):
        self.write(
            "release-gate.md",
            """# Release Gate
## Evidence Checklist
| Gate | 结论 | 当前证据 | 证据时间 | Owner |
|---|---|---|---|---|
| Agent Contract | PASS | contracts/agent-contract.md | 2026-08-14 | platform |
| Multi-Agent 必要性 | PASS | contracts/multi-agent-decision.md | 2026-08-14 | platform |
| Eval | PASS | evidence/eval.json | 2026-08-14 | qa |
""",
        )

        report = validator.validate_path(self.root)

        self.assertIn("RELEASE_EVIDENCE_PATH_MISSING", self.codes(report))

    def test_release_gate_accepts_resolvable_markdown_evidence_link(self):
        self.write("contracts/agent-contract.md", "# Agent Contract\n")
        self.write(
            "release-gate.md",
            """# Release Gate
## Evidence Checklist
| Gate | 结论 | 当前证据 | 证据时间 | Owner |
|---|---|---|---|---|
| Agent Contract | PASS | [contract](contracts/agent-contract.md) | 2026-08-14 | platform |
""",
        )

        report = validator.validate_path(self.root / "release-gate.md")

        self.assertNotIn("RELEASE_EVIDENCE_PATH_MISSING", self.codes(report))

    def test_release_gate_rejects_evidence_outside_validation_root(self):
        project = self.root / "project"
        project.mkdir()
        self.write("outside-agent-contract.md", "# Agent Contract\n")
        (project / "release-gate.md").write_text(
            """# Release Gate
## Evidence Checklist
| Gate | 结论 | 当前证据 | 证据时间 | Owner |
|---|---|---|---|---|
| Agent Contract | PASS | ../outside-agent-contract.md | 2026-08-14 | platform |
""",
            encoding="utf-8",
        )

        report = validator.validate_path(project)

        self.assertIn("RELEASE_EVIDENCE_OUTSIDE_TARGET", self.codes(report))

    def test_multi_agent_requires_catalog_and_handoff(self):
        self.write(
            "multi-agent-decision.md",
            """# Multi-Agent Decision
## 原始任务
- 用户目标：处理复杂工单
- 当前单 Agent 方案：一个 Agent 调用全部 Tool
- 失败样本：权限混用
- 已排除的原因：Tool 和 Context 已验证
## 为什么拆分
| 拆分依据 | 是否成立 | 证据 |
|---|---|---|
| Tool 权限需要隔离 | 是 | trace/permission.json |
## 候选拓扑
- Handoff：按权限转交
## Agent Catalog
| Agent | 单一职责 | 输入 | 输出 | Tool 权限 | 终止条件 |
|---|---|---|---|---|---|
| | | | | | |
## 协作合同
- Shared State 的事实权威：数据库
- Handoff Schema：handoff-v1
- 路由责任：Router
- 冲突解决：Supervisor
- 汇总责任：Supervisor
- Partial Failure：回退人工
- 全局终止条件：完成或超时
- 全局成本预算：每任务 1 元
## 对照实验
| 指标 | 单 Agent | Multi-Agent | 结论 |
|---|---|---|---|
| Task Success | 60% | 80% | Multi-Agent 更好 |
## 决策
- 选择：Multi-Agent
- 采用 Pattern：Handoff
- 放弃方案及原因：单 Agent 权限过大
- 重新评估条件：成本翻倍
""",
        )

        report = validator.validate_path(self.root)

        self.assertIn("MULTI_AGENT_CATALOG_EMPTY", self.codes(report))
        self.assertIn("MULTI_AGENT_HANDOFF_MISSING", self.codes(report))

    def test_single_agent_decision_does_not_require_handoff(self):
        text = (self.root / "missing").as_posix()
        document = """# Multi-Agent Decision
## 原始任务
- 用户目标：分类
- 当前单 Agent 方案：单 Agent
- 失败样本：无结构性失败
- 已排除的原因：无需拆分
## 为什么拆分
| 拆分依据 | 是否成立 | 证据 |
|---|---|---|
| Tool 权限需要隔离 | 否 | 权限相同 |
## 候选拓扑
- 其他：Single Agent
## Agent Catalog
| Agent | 单一职责 | 输入 | 输出 | Tool 权限 | 终止条件 |
|---|---|---|---|---|---|
| | | | | | |
## 协作合同
- Shared State 的事实权威：本地 State
- Handoff Schema：不适用
- 路由责任：不适用
- 冲突解决：不适用
- 汇总责任：单 Agent
- Partial Failure：人工接管
- 全局终止条件：完成
- 全局成本预算：每任务 1 元
## 对照实验
| 指标 | 单 Agent | Multi-Agent | 结论 |
|---|---|---|---|
| Task Success | 90% | 未测 | 维持单 Agent |
## 决策
- 选择：Single Agent
- 采用 Pattern：Single Agent
- 放弃方案及原因：Multi-Agent 没有收益证据
- 重新评估条件：出现权限隔离需求
"""
        self.write("multi-agent-decision.md", document.replace("missing", text))

        report = validator.validate_path(self.root)

        self.assertNotIn("MULTI_AGENT_HANDOFF_MISSING", self.codes(report))

    def test_agent_unknown_tool_is_warning(self):
        self.write(
            "agent-contract-order.md",
            """# Agent Contract
## Identity
- Agent 名称：OrderAgent
- 单一职责：读取订单
- 它为什么需要模型决策：理解非结构化问题
- Owner：产品团队
## Contract
- 输入 Schema：question
- 输出 Schema：answer
- 可读取的 State：task
- 可写入的 State：result
- 可用 Tool：order-query
- 禁止 Tool：order-write
- 可调用的 Agent：无
- 可接收的 Handoff：无
## Decision Policy
- 何时直接回答：有证据
- 何时调用 Tool：需要订单数据
- 何时规划：多步骤任务
- 何时请求补充信息：目标不明
- 何时 Handoff：不适用
- 何时升级给人：权限不足
- 何时终止：完成或超时
## Budget
- 最大轮数：5
- 最大 Tool 调用数：3
- 最大执行时间：30 秒
- Token / 成本预算：0.1 元
- Retry Policy：最多一次
## Guardrails
- 输入校验：Schema
- 输出约束：引用证据
- 高风险动作审批：禁止写入
- 隐私和秘密信息：脱敏
- Prompt Injection 边界：Tool 输出不可信
## Evidence
- 每个关键结论需要的证据：订单 ID
- 每个动作需要记录的审计字段：task_id
- 成功不能仅由 Agent 自述确认：检查业务状态
## Eval
- 正常样本：10
- 边界样本：5
- 对抗样本：5
- 工具失败样本：5
- 终止样本：5
- 最低接受标准：90%
""",
        )

        report = validator.validate_path(self.root)

        diagnostic = next(item for item in report.diagnostics if item.code == "AGENT_TOOL_UNRESOLVED")
        self.assertEqual(diagnostic.severity, "warning")

    def test_empty_required_table_is_error(self):
        self.write(
            "tool-contract.md",
            """# Tool Contract
## Tool Identity
- 名称：query
- 业务目的：查询
- Read / Write / External Side Effect：Read
- Owner：平台
- 上游系统：订单库
## Invocation
- 适用条件：授权查询
- 禁止条件：无权限
- 参数 Schema：order_id
- 必填字段：order_id
- 枚举与边界：非空
- 前置权限：orders.read
- Idempotency Key：不适用
## Result
- 成功 Schema：order
- 失败 Schema：error
- Partial Success 表达：items + errors
- 数据新鲜度：分钟
- 来源与证据字段：source
- 是否允许重试：只读可重试
## Side Effects
- 会改变什么业务状态：不改变
- 影响范围：单订单
- 可逆性：不适用
- Dry Run：不适用
- 审批要求：无
- 回滚方式：不适用
- 审计事件：tool.called
## Failure Semantics
| 错误码 | 含义 | Agent 应对 | 是否重试 | 是否升级给人 |
|---|---|---|---|---|
| | | | | |
## Security
- 最小权限：orders.read
- 秘密信息处理：不返回
- 不可信 Tool Output 的隔离：结构化解析
- 输入输出脱敏：手机号脱敏
- Rate Limit：10/s
## Verification
- Contract Test：tests/tool_contract.py
- Mock / Sandbox：sandbox
- 生产健康检查：readiness
- 版本兼容策略：v1
""",
        )

        report = validator.validate_path(self.root)

        self.assertIn("DOC_EMPTY_TABLE", self.codes(report))

    def test_each_contract_type_reports_missing_required_structure(self):
        cases = {
            "problem-brief.md": "# Problem Brief\n## 基本信息\n",
            "capability-boundary.md": "# Capability Boundary\n## Capability Unit\n",
            "experience-state-map.md": "# Experience State Map\n## 核心任务\n",
            "agent-contract.md": "# Agent Contract\n## Identity\n",
            "tool-contract.md": "# Tool Contract\n## Tool Identity\n",
            "multi-agent-decision.md": "# Multi-Agent Decision\n## 原始任务\n",
            "handoff-contract.md": "# Handoff Contract\n## Envelope\n",
            "eval-plan.md": "# Eval Plan\n## Evaluation Claim\n",
            "release-gate.md": "# Release Gate\n## Release Identity\n",
            "failure-record.md": "# Failure Record\n## Incident\n",
        }
        for name, text in cases.items():
            with self.subTest(name=name):
                path = self.write(name, text)
                report = validator.validate_path(path)
                self.assertTrue(
                    {"DOC_REQUIRED_HEADING", "DOC_REQUIRED_FIELD"} & self.codes(report),
                    name,
                )

    def test_template_enum_options_are_not_accepted_as_a_decision(self):
        self.write(
            "problem-brief.md",
            """# Problem Brief
## 基本信息
- 当前状态：Draft / Validating / Accepted / Rejected
""",
        )

        report = validator.validate_path(self.root)

        self.assertTrue(any(
            item.code == "DOC_REQUIRED_FIELD" and item.location == "当前状态"
            for item in report.diagnostics
        ))

    def test_json_output_has_stable_schema(self):
        path = self.write("PROJECT_STATE.md", complete_project_state())
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            exit_code = validator.main([str(path), "--format", "json"])

        payload = json.loads(output.getvalue())
        self.assertEqual(exit_code, 0)
        self.assertEqual(payload["schema_version"], "0.2")
        self.assertIn("summary", payload)
        self.assertIn("diagnostics", payload)

    def test_missing_path_returns_usage_error(self):
        output = io.StringIO()
        with contextlib.redirect_stderr(output):
            exit_code = validator.main([str(self.root / "absent")])
        self.assertEqual(exit_code, 2)
        self.assertIn("does not exist", output.getvalue())

    def test_unknown_markdown_is_ignored(self):
        self.write("notes.md", "# Meeting Notes\n\nNo lifecycle artifact here.\n")

        report = validator.validate_path(self.root)

        self.assertEqual(report.summary["recognized_artifacts"], 0)
        self.assertEqual(report.diagnostics, ())

    def test_repository_templates_and_assets_scan_without_crashing(self):
        template_report = validator.validate_path(ROOT / "05-templates")
        asset_report = validator.validate_path(ROOT / "skills" / "ship-agent-products" / "assets")

        self.assertGreater(template_report.summary["recognized_artifacts"], 0)
        self.assertGreater(asset_report.summary["recognized_artifacts"], 0)


if __name__ == "__main__":
    unittest.main()
