#!/usr/bin/env python3
from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Sequence
from urllib.parse import unquote

SCHEMA_VERSION = "0.2"
IGNORED_DIRECTORIES = {
    ".git",
    ".idea",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    "vendor",
}
PLACEHOLDER_VALUES = {
    "",
    "-",
    "—",
    "...",
    "…",
    "todo",
    "tbd",
    "fixme",
    "待定",
    "待补充",
    "待填写",
    "unknown",
    "draft / validating / accepted / rejected",
    "continue / pivot / stop",
    "supported / assisted / unsupported",
    "pass / conditional / blocked / not assessed",
    "read / write / external side effect",
    "single agent / workflow / multi-agent",
}
NONE_VALUES = {"无", "none", "n/a", "na", "不适用", "not applicable"}
UNLOCATABLE_EVIDENCE = {"已完成", "完成", "通过", "pass", "passed", "ok", "成功"}
MATURITY_LEVELS = (
    "ABSENT",
    "DOCUMENTED",
    "IMPLEMENTED",
    "INTEGRATED",
    "RUNTIME_VERIFIED",
    "USER_VERIFIED",
    "PRODUCTION_PROVEN",
)
MATURITY_INDEX = {level: index for index, level in enumerate(MATURITY_LEVELS)}


@dataclass(frozen=True)
class Diagnostic:
    code: str
    severity: str
    artifact: str
    path: str
    location: str
    message: str
    remediation: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


@dataclass(frozen=True)
class MarkdownTable:
    section: str
    headers: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]


@dataclass(frozen=True)
class Artifact:
    kind: str
    path: Path
    root: Path
    text: str
    headings: tuple[str, ...]
    sections: dict[str, tuple[str, ...]]
    fields: dict[str, tuple[str, ...]]
    tables: tuple[MarkdownTable, ...]


@dataclass(frozen=True)
class ValidationReport:
    target: str
    scanned_files: int
    artifacts: tuple[Artifact, ...]
    diagnostics: tuple[Diagnostic, ...]

    @property
    def summary(self) -> dict[str, int]:
        return {
            "scanned_files": self.scanned_files,
            "recognized_artifacts": len(self.artifacts),
            "errors": sum(item.severity == "error" for item in self.diagnostics),
            "warnings": sum(item.severity == "warning" for item in self.diagnostics),
            "info": sum(item.severity == "info" for item in self.diagnostics),
        }

    def to_dict(self) -> dict[str, object]:
        return {
            "schema_version": SCHEMA_VERSION,
            "target": self.target,
            "summary": self.summary,
            "diagnostics": [item.to_dict() for item in self.diagnostics],
        }


@dataclass(frozen=True)
class ArtifactSpec:
    heading_groups: tuple[tuple[str, ...], ...]
    required_fields: tuple[str, ...]
    nonempty_tables: tuple[str, ...] = ()


class ValidationInputError(Exception):
    pass


def normalize(value: str) -> str:
    value = value.strip().strip("`*_#")
    value = value.replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", value).casefold()


def is_meaningful(value: str) -> bool:
    normalized = normalize(value).strip("<>[]{}（）()")
    return normalized not in PLACEHOLDER_VALUES


def is_applicable(value: str) -> bool:
    return is_meaningful(value) and normalize(value) not in NONE_VALUES


def parse_cells(line: str) -> tuple[str, ...]:
    return tuple(cell.strip() for cell in line.strip().strip("|").split("|"))


def is_separator_row(cells: Sequence[str]) -> bool:
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell.strip()) for cell in cells)


def parse_tables(section: str, lines: Sequence[str]) -> list[MarkdownTable]:
    tables: list[MarkdownTable] = []
    index = 0
    while index + 1 < len(lines):
        first = lines[index].strip()
        second = lines[index + 1].strip()
        if not (first.startswith("|") and second.startswith("|")):
            index += 1
            continue
        headers = parse_cells(first)
        separator = parse_cells(second)
        if not is_separator_row(separator):
            index += 1
            continue
        rows: list[tuple[str, ...]] = []
        index += 2
        while index < len(lines) and lines[index].strip().startswith("|"):
            rows.append(parse_cells(lines[index]))
            index += 1
        tables.append(MarkdownTable(section=section, headers=headers, rows=tuple(rows)))
    return tables


def parse_fields(lines: Iterable[str]) -> dict[str, list[str]]:
    fields: dict[str, list[str]] = {}
    pattern = re.compile(r"^\s*-\s*(?:`([^`]+)`|([^：:]+?))[：:]\s*(.*)\s*$")
    for line in lines:
        match = pattern.match(line)
        if not match:
            continue
        label = normalize(match.group(1) or match.group(2))
        fields.setdefault(label, []).append(match.group(3).strip())
    return fields


def parse_markdown(path: Path, root: Path, kind: str, text: str) -> Artifact:
    headings: list[str] = []
    sections_mutable: dict[str, list[str]] = {"": []}
    current_section = ""
    for line in text.splitlines():
        match = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if match:
            heading = match.group(2).strip()
            headings.append(heading)
            current_section = normalize(heading)
            sections_mutable.setdefault(current_section, [])
            continue
        sections_mutable.setdefault(current_section, []).append(line)
    all_lines = [line for lines in sections_mutable.values() for line in lines]
    fields = {key: tuple(values) for key, values in parse_fields(all_lines).items()}
    tables = [
        table
        for section, lines in sections_mutable.items()
        for table in parse_tables(section, lines)
    ]
    return Artifact(
        kind=kind,
        path=path,
        root=root,
        text=text,
        headings=tuple(headings),
        sections={key: tuple(lines) for key, lines in sections_mutable.items()},
        fields=fields,
        tables=tuple(tables),
    )


FILENAME_PATTERNS = (
    ("project-state", ("project_state.md", "project-state.md", "09-project-state.md")),
    ("problem-brief", ("problem-brief.md", "01-problem-brief.md")),
    ("capability-boundary", ("capability-boundary.md", "02-capability-boundary.md")),
    ("experience-state-map", ("experience-state-map.md", "11-experience-state-map.md")),
    ("agent-contract", ("agent-contract*.md", "03-agent-contract.md")),
    ("tool-contract", ("tool-contract*.md", "04-tool-contract.md")),
    ("multi-agent-decision", ("multi-agent-decision.md", "05-multi-agent-decision.md")),
    ("handoff-contract", ("handoff-contract*.md", "06-handoff-contract.md")),
    ("eval-plan", ("eval-plan.md", "07-eval-plan.md")),
    ("release-gate", ("release-gate.md", "08-release-gate.md")),
    ("failure-record", ("failure-record*.md", "10-failure-record.md")),
)

TITLE_MARKERS = (
    ("project-state", ("project_state", "project state")),
    ("problem-brief", ("problem brief",)),
    ("capability-boundary", ("capability boundary",)),
    ("experience-state-map", ("experience state map",)),
    ("multi-agent-decision", ("multi-agent decision",)),
    ("agent-contract", ("agent contract",)),
    ("tool-contract", ("tool contract",)),
    ("handoff-contract", ("handoff contract",)),
    ("eval-plan", ("eval plan",)),
    ("release-gate", ("release gate",)),
    ("failure-record", ("failure record",)),
)


def classify_artifact(path: Path, text: str) -> str | None:
    filename = path.name.casefold()
    for kind, patterns in FILENAME_PATTERNS:
        if any(fnmatch.fnmatch(filename, pattern) for pattern in patterns):
            return kind
    title_match = re.search(r"^#\s+(.+?)\s*$", text, flags=re.MULTILINE)
    if not title_match:
        return None
    title = normalize(title_match.group(1)).removesuffix(" template")
    for kind, markers in TITLE_MARKERS:
        if any(marker in title for marker in markers):
            return kind
    return None


def should_ignore(path: Path, root: Path) -> bool:
    try:
        relative_parts = path.relative_to(root).parts[:-1]
    except ValueError:
        relative_parts = path.parts[:-1]
    return any(part in IGNORED_DIRECTORIES or part.startswith(".") for part in relative_parts)


def is_within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
    except ValueError:
        return False
    return True


def markdown_paths(target: Path) -> list[Path]:
    root = target.parent if target.is_file() else target
    if target.is_file():
        return [target] if target.suffix.casefold() == ".md" else []
    paths: list[Path] = []
    for path in target.rglob("*.md"):
        if should_ignore(path, target):
            continue
        if path.is_symlink():
            raise ValidationInputError(f"refusing symbolic link: {path}")
        resolved = path.resolve()
        if not is_within(resolved, root):
            raise ValidationInputError(f"path escapes validation root: {path}")
        paths.append(path)
    return sorted(paths)


def discover_artifacts(target: Path) -> tuple[int, tuple[Artifact, ...]]:
    root = target.parent if target.is_file() else target
    paths = markdown_paths(target)
    artifacts: list[Artifact] = []
    for path in paths:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            raise ValidationInputError(f"cannot read {path}: {error}") from error
        kind = classify_artifact(path, text)
        if kind:
            artifacts.append(parse_markdown(path, root, kind, text))
    return len(paths), tuple(artifacts)


def diagnostic(
    artifact: Artifact,
    code: str,
    severity: str,
    location: str,
    message: str,
    remediation: str,
) -> Diagnostic:
    return Diagnostic(
        code=code,
        severity=severity,
        artifact=artifact.kind,
        path=str(artifact.path),
        location=location,
        message=message,
        remediation=remediation,
    )


def heading_present(artifact: Artifact, alternatives: Sequence[str]) -> bool:
    normalized_headings = {normalize(item) for item in artifact.headings}
    return any(normalize(item) in normalized_headings for item in alternatives)


def section_lines(artifact: Artifact, alternatives: Sequence[str]) -> tuple[str, ...]:
    for alternative in alternatives:
        lines = artifact.sections.get(normalize(alternative))
        if lines is not None:
            return lines
    return ()


def field_values(artifact: Artifact, label: str) -> tuple[str, ...]:
    return artifact.fields.get(normalize(label), ())


def field_value(artifact: Artifact, label: str) -> str:
    values = field_values(artifact, label)
    return values[0] if values else ""


def first_field_value(artifact: Artifact, labels: Sequence[str]) -> str:
    for label in labels:
        value = field_value(artifact, label)
        if value:
            return value
    return ""


def table_for_section(artifact: Artifact, alternatives: Sequence[str]) -> MarkdownTable | None:
    sections = {normalize(item) for item in alternatives}
    return next((table for table in artifact.tables if table.section in sections), None)


def meaningful_rows(table: MarkdownTable | None) -> list[tuple[str, ...]]:
    if table is None:
        return []
    return [row for row in table.rows if any(is_meaningful(cell) for cell in row)]


def cell_by_headers(row: Sequence[str], headers: Sequence[str], alternatives: Sequence[str]) -> str:
    normalized_headers = [normalize(header) for header in headers]
    for alternative in alternatives:
        label = normalize(alternative)
        if label in normalized_headers:
            index = normalized_headers.index(label)
            return row[index] if index < len(row) else ""
    return ""


ARTIFACT_SPECS: dict[str, ArtifactSpec] = {
    "problem-brief": ArtifactSpec(
        heading_groups=(("基本信息",), ("用户与任务",), ("当前方式",), ("痛点证据",), ("为什么考虑 AI",), ("假设清单",), ("最小验证",), ("决策",)),
        required_fields=("项目名称", "Owner", "日期", "当前状态", "目标用户", "发生场景", "用户真正想完成的 Job", "完成的外部判据", "失败或延迟的代价", "当前流程", "用户现有替代方案", "为什么规则、搜索、表单或普通 Workflow 不足", "需要 Agent 还是一次模型调用", "本轮最小实验", "明确不做什么", "Go 条件", "No-Go 条件", "结论", "依据", "下一 Gate"),
        nonempty_tables=("痛点证据", "假设清单"),
    ),
    "capability-boundary": ArtifactSpec(
        heading_groups=(("Capability Unit",), ("能力矩阵",), ("Supported",), ("Assisted",), ("Unsupported",), ("风险等级",), ("变更记录",)),
        required_fields=("能力名称", "目标用户任务", "入口条件", "期望输出或动作", "外部完成判据", "支持的输入范围", "允许执行的动作", "必须具备的数据与权限", "成功标准", "Agent 可以完成的部分", "必须由人补充或确认的部分", "Escalation 条件", "明确不支持的请求", "不支持原因", "系统应如何拒绝或转交"),
        nonempty_tables=("能力矩阵", "风险等级"),
    ),
    "experience-state-map": ArtifactSpec(
        heading_groups=(("核心任务",), ("状态地图",), ("理解与纠正",), ("Action 与审批",), ("恢复与接管",), ("Gate 决策",)),
        required_fields=("目标用户与场景", "用户要完成的 Job", "外部完成判据", "最严重错误", "需要用户承担的决策", "系统如何展示它对目标、约束和对象的理解", "用户可以在哪些节点纠正", "Pause / Resume", "Cancel", "Retry 与幂等", "Checkpoint", "Human Takeover", "状态", "当前证据", "未覆盖状态", "明确禁止进入的下一步", "下一条最短验证路径"),
        nonempty_tables=("状态地图", "Action 与审批"),
    ),
    "agent-contract": ArtifactSpec(
        heading_groups=(("Identity",), ("Contract",), ("Decision Policy",), ("Budget",), ("Guardrails",), ("Evidence",), ("Eval",)),
        required_fields=("Agent 名称", "单一职责", "输入 Schema", "输出 Schema", "可读取的 State", "可写入的 State", "可用 Tool", "禁止 Tool", "何时终止", "最大轮数", "最大 Tool 调用数", "最大执行时间", "输入校验", "输出约束", "高风险动作审批", "最低接受标准"),
    ),
    "tool-contract": ArtifactSpec(
        heading_groups=(("Tool Identity",), ("Invocation",), ("Result",), ("Side Effects",), ("Failure Semantics",), ("Security",), ("Verification",)),
        required_fields=("名称", "业务目的", "Read / Write / External Side Effect", "参数 Schema", "前置权限", "Idempotency Key", "成功 Schema", "失败 Schema", "会改变什么业务状态", "可逆性", "审批要求", "回滚方式", "审计事件", "最小权限", "Contract Test"),
        nonempty_tables=("Failure Semantics",),
    ),
    "multi-agent-decision": ArtifactSpec(
        heading_groups=(("原始任务",), ("为什么拆分",), ("候选拓扑",), ("Agent Catalog",), ("协作合同",), ("对照实验",), ("决策",)),
        required_fields=("用户目标", "当前单 Agent 方案", "失败样本", "已排除的原因", "Shared State 的事实权威", "Handoff Schema", "全局终止条件", "全局成本预算", "选择", "放弃方案及原因", "重新评估条件"),
        nonempty_tables=("为什么拆分", "对照实验"),
    ),
    "handoff-contract": ArtifactSpec(
        heading_groups=(("Envelope",), ("Payload",), ("Acceptance",), ("Completion",)),
        required_fields=("handoff_id", "from_agent", "to_agent", "task_id", "state_version", "created_at", "reason", "当前子任务", "事实来源", "尚未验证的推断", "接收方必须完成的动作", "完成判据", "允许的 Tool 和权限", "剩余预算", "接收方是否接受", "最终责任 Agent"),
    ),
    "eval-plan": ArtifactSpec(
        heading_groups=(("Evaluation Claim",), ("Baselines",), ("Dataset",), ("Metrics",), ("Grading",), ("Process Evaluation",), ("Release Policy",)),
        required_fields=("要证明的能力", "目标用户与任务分布", "系统版本", "人工基线", "最简单 Workflow 基线", "Task Success Rate", "Critical Error Rate", "确定性断言", "必须通过指标", "Blocker", "回滚条件"),
        nonempty_tables=("Dataset",),
    ),
    "release-gate": ArtifactSpec(
        heading_groups=(("Release Identity",), ("Evidence Checklist",), ("Operational Readiness",), ("Known Risks",), ("Decision",)),
        required_fields=("版本", "Owner", "目标环境", "变更范围", "回滚版本", "灰度策略", "Kill Switch", "告警", "On-call", "人工接管", "决策人", "决策时间"),
        nonempty_tables=("Evidence Checklist", "Known Risks"),
    ),
    "failure-record": ArtifactSpec(
        heading_groups=(("Incident",), ("Expected vs Actual",), ("Evidence",), ("Localization",), ("Root Cause",), ("Resolution",), ("Follow-up",)),
        required_fields=("Failure ID", "时间", "环境", "系统版本", "用户影响", "严重度", "用户目标", "预期外部结果", "实际外部结果", "Agent 自述结果", "两者差异", "Trace", "Tool 调用", "State 变化", "日志和指标", "复现步骤", "直接原因", "系统性原因", "为什么现有 Eval / Gate 没发现", "根因修复", "新增 Eval", "回归证据", "Owner 与截止时间"),
    ),
}


def validate_common_structure(artifact: Artifact) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    normalized_headings = [normalize(item) for item in artifact.headings]
    for heading in sorted(set(normalized_headings)):
        if normalized_headings.count(heading) > 1:
            diagnostics.append(diagnostic(
                artifact,
                "DOC_DUPLICATE_HEADING",
                "error",
                heading,
                "Required headings must identify one authoritative section.",
                "Merge duplicate sections and keep one heading.",
            ))
    spec = ARTIFACT_SPECS.get(artifact.kind)
    if spec:
        for alternatives in spec.heading_groups:
            if not heading_present(artifact, alternatives):
                diagnostics.append(diagnostic(
                    artifact,
                    "DOC_REQUIRED_HEADING",
                    "error",
                    " / ".join(alternatives),
                    "A required contract section is missing.",
                    f"Add one of these headings: {', '.join(alternatives)}.",
                ))
        for label in spec.required_fields:
            value = field_value(artifact, label)
            if not is_meaningful(value):
                diagnostics.append(diagnostic(
                    artifact,
                    "DOC_REQUIRED_FIELD",
                    "error",
                    label,
                    "A required contract field is missing or still a placeholder.",
                    f"Provide an explicit value for '{label}'.",
                ))
        for section in spec.nonempty_tables:
            table = table_for_section(artifact, (section,))
            if not meaningful_rows(table):
                diagnostics.append(diagnostic(
                    artifact,
                    "DOC_EMPTY_TABLE",
                    "error",
                    section,
                    "A required table has no non-empty data row.",
                    f"Add at least one evidence-bearing row to '{section}'.",
                ))
    diagnostics.extend(validate_local_links(artifact))
    return diagnostics


def validate_local_links(artifact: Artifact) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", artifact.text):
        clean_target = unquote(target.split("#", 1)[0].strip())
        if not clean_target or "://" in clean_target or clean_target.startswith("mailto:"):
            continue
        resolved = (artifact.path.parent / clean_target).resolve()
        if not is_within(resolved, artifact.root):
            diagnostics.append(diagnostic(
                artifact,
                "DOC_LOCAL_LINK_OUTSIDE_TARGET",
                "error",
                clean_target,
                "A local link resolves outside the validation root.",
                "Move the evidence under the project root or identify it as an external authority URL.",
            ))
            continue
        if not resolved.exists():
            diagnostics.append(diagnostic(
                artifact,
                "DOC_LOCAL_LINK_MISSING",
                "warning",
                clean_target,
                "A local evidence or authority link cannot be resolved.",
                "Fix the relative path or remove the stale link.",
            ))
    return diagnostics


PROJECT_STATE_HEADINGS = (
    ("Snapshot",),
    ("已证实事实", "Confirmed Facts"),
    ("未验证假设", "Unverified Assumptions"),
    ("Implementation Coverage",),
    ("Current Design",),
    ("Current Evidence",),
    ("Open Risks",),
    ("Decisions Needed",),
    ("下一条最短验证路径", "Next Shortest Path"),
    ("新对话启动提示", "New Conversation Prompt"),
)


def maturity_level(value: str) -> str:
    return value.strip().strip("`*_").upper().replace(" ", "_").replace("-", "_")


def validate_implementation_coverage(artifact: Artifact) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    table = table_for_section(artifact, ("Implementation Coverage",))
    rows = meaningful_rows(table)
    if table is None or not rows:
        return [diagnostic(
            artifact,
            "PS_IMPLEMENTATION_COVERAGE_MISSING",
            "error",
            "Implementation Coverage",
            "Project State has no capability maturity evidence matrix.",
            "Add at least one Capability row with target maturity, observed maturity, evidence, status, and next gap.",
        )]

    for row in rows:
        capability = cell_by_headers(row, table.headers, ("Capability", "能力"))
        if not is_meaningful(capability):
            continue
        target = maturity_level(cell_by_headers(row, table.headers, ("目标成熟度", "Target Maturity")))
        observed = maturity_level(cell_by_headers(row, table.headers, ("当前成熟度", "Observed Maturity")))
        invalid = [value for value in (target, observed) if value not in MATURITY_INDEX]
        if invalid:
            diagnostics.append(diagnostic(
                artifact,
                "PS_MATURITY_INVALID",
                "error",
                f"Implementation Coverage / {capability}",
                f"Capability maturity contains unsupported value(s): {', '.join(invalid)}.",
                f"Use one of: {', '.join(MATURITY_LEVELS)}.",
            ))
            continue

        observed_index = MATURITY_INDEX[observed]
        evidence_requirements = (
            ("DOCUMENTED", ("设计依据", "Design Authority"), "design authority"),
            ("IMPLEMENTED", ("实现证据", "Implementation Evidence"), "implementation evidence"),
            ("INTEGRATED", ("集成证据", "Integration Evidence"), "integration evidence"),
            ("RUNTIME_VERIFIED", ("运行证据", "Runtime Evidence"), "current runtime evidence with verification time"),
            ("USER_VERIFIED", ("用户/生产结果", "用户结果", "User Outcome"), "user outcome evidence"),
            ("PRODUCTION_PROVEN", ("用户/生产结果", "生产证据", "Production Outcome"), "production outcome evidence"),
        )
        for required_level, headers, label in evidence_requirements:
            if observed_index < MATURITY_INDEX[required_level]:
                continue
            value = cell_by_headers(row, table.headers, headers)
            missing = not is_applicable(value)
            if required_level == "RUNTIME_VERIFIED" and not missing:
                missing = not bool(re.search(r"\b20\d{2}[-/]\d{1,2}[-/]\d{1,2}\b", value))
            if missing:
                diagnostics.append(diagnostic(
                    artifact,
                    "PS_MATURITY_EVIDENCE",
                    "error",
                    f"Implementation Coverage / {capability} / {required_level}",
                    f"Observed maturity {observed} is not supported by {label}.",
                    f"Add locatable {label} or lower the observed maturity.",
                ))

        if observed_index < MATURITY_INDEX[target]:
            status = normalize(cell_by_headers(row, table.headers, ("状态", "Status")))
            if status not in {"partial", "blocked"}:
                diagnostics.append(diagnostic(
                    artifact,
                    "PS_MATURITY_GAP_STATUS",
                    "error",
                    f"Implementation Coverage / {capability} / Status",
                    f"Observed maturity {observed} is below target {target} but the row is not PARTIAL or BLOCKED.",
                    "Set Status to PARTIAL or BLOCKED and keep the capability on the active delivery path.",
                ))
            next_gap = cell_by_headers(row, table.headers, ("下一差距", "Next Gap", "Next Delivery Action"))
            if not is_meaningful(next_gap):
                diagnostics.append(diagnostic(
                    artifact,
                    "PS_MATURITY_GAP_NEXT",
                    "error",
                    f"Implementation Coverage / {capability} / Next Gap",
                    "A capability below target maturity has no concrete next delivery action.",
                    "Name the smallest implementation, integration, runtime, user, or production action that closes the next maturity gap.",
                ))
    return diagnostics


def validate_project_state(artifact: Artifact) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    for alternatives in PROJECT_STATE_HEADINGS:
        if not heading_present(artifact, alternatives):
            diagnostics.append(diagnostic(
                artifact,
                "DOC_REQUIRED_HEADING",
                "error",
                " / ".join(alternatives),
                "A required Project State section is missing.",
                f"Add one of these headings: {', '.join(alternatives)}.",
            ))
    required_field_groups = (
        ("目标交付级别", "Target Delivery Level"),
        ("当前生命周期阶段",),
        ("当前 Gate",),
        ("更新时间", "更新时间与核验人"),
        ("权威需求 / 设计 / Contract", "权威材料", "Authority"),
    )
    for alternatives in required_field_groups:
        value = first_field_value(artifact, alternatives)
        if not is_meaningful(value):
            diagnostics.append(diagnostic(
                artifact,
                "PS_REQUIRED_FIELD",
                "error",
                " / ".join(alternatives),
                "Project State lacks a required routing or authority value.",
                f"Provide one of: {', '.join(alternatives)}.",
            ))

    diagnostics.extend(validate_implementation_coverage(artifact))

    fact_table = table_for_section(artifact, ("已证实事实", "Confirmed Facts"))
    fact_rows = meaningful_rows(fact_table)
    if fact_table:
        for row in fact_rows:
            fact = cell_by_headers(row, fact_table.headers, ("Current Fact", "事实"))
            if not is_meaningful(fact):
                continue
            evidence = cell_by_headers(row, fact_table.headers, ("当前证据", "证据"))
            checked_at = cell_by_headers(row, fact_table.headers, ("核验时间", "Checked At"))
            if not is_meaningful(evidence):
                diagnostics.append(diagnostic(
                    artifact,
                    "PS_FACT_EVIDENCE",
                    "error",
                    "已证实事实 / Evidence",
                    "A Current Fact has no externally checkable evidence reference.",
                    "Link or identify the current evidence for this fact.",
                ))
            if not is_meaningful(checked_at):
                diagnostics.append(diagnostic(
                    artifact,
                    "PS_FACT_CHECKED_AT",
                    "error",
                    "已证实事实 / Checked At",
                    "A Current Fact has no verification time.",
                    "Record when the evidence was last checked.",
                ))

    risk_table = table_for_section(artifact, ("Open Risks",))
    if risk_table:
        for row in meaningful_rows(risk_table):
            risk = cell_by_headers(row, risk_table.headers, ("风险", "Risk"))
            if not is_meaningful(risk):
                continue
            values = (
                cell_by_headers(row, risk_table.headers, ("严重度", "Severity")),
                cell_by_headers(row, risk_table.headers, ("当前处理", "Mitigation")),
                cell_by_headers(row, risk_table.headers, ("阻塞 Gate", "Blocking Gate")),
            )
            if any(not is_meaningful(value) for value in values):
                diagnostics.append(diagnostic(
                    artifact,
                    "PS_RISK_INCOMPLETE",
                    "error",
                    "Open Risks",
                    "An open risk lacks severity, mitigation, or the Gate it blocks.",
                    "Complete severity, current treatment, and blocking Gate for this risk.",
                ))

    shortest_path = section_lines(artifact, ("下一条最短验证路径", "Next Shortest Path"))
    has_next_action = any(
        is_meaningful(match.group(1))
        for line in shortest_path
        if (match := re.match(r"^\s*\d+[.)]\s*(.*)$", line))
    )
    if not has_next_action:
        diagnostics.append(diagnostic(
            artifact,
            "PS_NEXT_PATH",
            "error",
            "下一条最短验证路径",
            "Project State has no concrete next verification action.",
            "Add one numbered action with an observable completion result.",
        ))

    gate_status = first_field_value(artifact, ("当前 Gate 状态", "Gate 状态"))
    if is_meaningful(gate_status) and normalize(gate_status) not in {
        "pass",
        "conditional",
        "blocked",
        "not assessed",
    }:
        diagnostics.append(diagnostic(
            artifact,
            "PS_GATE_STATUS_INVALID",
            "error",
            "当前 Gate 状态",
            "Gate status is outside the supported decision states.",
            "Use PASS, CONDITIONAL, BLOCKED, or NOT ASSESSED.",
        ))
    history_table = table_for_section(artifact, ("历史证据", "Historical Evidence"))
    if normalize(gate_status) == "pass" and not fact_rows and meaningful_rows(history_table):
        diagnostics.append(diagnostic(
            artifact,
            "PS_PASS_HISTORICAL_ONLY",
            "warning",
            "当前 Gate 状态",
            "Gate is marked PASS using only historical evidence.",
            "Recheck volatile evidence and record Current Facts before retaining PASS.",
        ))

    prompt_text = "\n".join(section_lines(artifact, ("新对话启动提示", "New Conversation Prompt")))
    if not re.search(r"重新核验|重新验证|重验|recheck", prompt_text, flags=re.IGNORECASE):
        diagnostics.append(diagnostic(
            artifact,
            "PS_RECHECK_PROMPT",
            "warning",
            "新对话启动提示",
            "The recovery prompt does not require volatile facts to be rechecked.",
            "Tell the next conversation to recheck volatile evidence before making claims.",
        ))

    evidence_lines = section_lines(artifact, ("Current Evidence",))
    for label, values in parse_fields(evidence_lines).items():
        for value in values:
            if normalize(value) in UNLOCATABLE_EVIDENCE:
                diagnostics.append(diagnostic(
                    artifact,
                    "PS_UNLOCATABLE_EVIDENCE",
                    "warning",
                    label,
                    "Current Evidence is a status claim without a locatable source.",
                    "Replace the status word with a path, command result, Trace, Eval, commit, or deployment identifier.",
                ))
    return diagnostics


def split_names(value: str) -> list[str]:
    return [item.strip() for item in re.split(r"[,，;；\n]+", value) if is_applicable(item.strip())]


def local_reference_target(value: str) -> str:
    markdown_link = re.fullmatch(r"\[[^\]]*\]\(([^)]+)\)", value.strip())
    target = markdown_link.group(1) if markdown_link else value
    return unquote(target.split("#", 1)[0].strip().strip("`"))


def validate_contract_consistency(artifacts: Sequence[Artifact]) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    tool_contracts = {
        normalize(field_value(artifact, "名称"))
        for artifact in artifacts
        if artifact.kind == "tool-contract" and is_meaningful(field_value(artifact, "名称"))
    }
    handoffs = [artifact for artifact in artifacts if artifact.kind == "handoff-contract"]
    for artifact in artifacts:
        if artifact.kind == "agent-contract":
            for tool_name in split_names(field_value(artifact, "可用 Tool")):
                if normalize(tool_name) not in tool_contracts:
                    diagnostics.append(diagnostic(
                        artifact,
                        "AGENT_TOOL_UNRESOLVED",
                        "warning",
                        "可用 Tool",
                        f"Tool '{tool_name}' has no matching local Tool Contract.",
                        "Add the Tool Contract or identify the external authority that defines it.",
                    ))
            invokes_agents = is_applicable(field_value(artifact, "可调用的 Agent"))
            receives_handoff = is_applicable(field_value(artifact, "可接收的 Handoff"))
            if (invokes_agents or receives_handoff) and not handoffs:
                diagnostics.append(diagnostic(
                    artifact,
                    "AGENT_HANDOFF_MISSING",
                    "error",
                    "Contract / Handoff",
                    "The Agent declares collaboration but no Handoff Contract is present.",
                    "Add a Handoff Contract defining payload, acceptance, completion, and ownership.",
                ))
        if artifact.kind == "multi-agent-decision":
            selection = normalize(field_value(artifact, "选择"))
            uses_multi_agent = "multi-agent" in selection or "multi agent" in selection or "多agent" in selection
            if uses_multi_agent:
                catalog = table_for_section(artifact, ("Agent Catalog",))
                if not meaningful_rows(catalog):
                    diagnostics.append(diagnostic(
                        artifact,
                        "MULTI_AGENT_CATALOG_EMPTY",
                        "error",
                        "Agent Catalog",
                        "Multi-Agent is selected but no Agent responsibility row is defined.",
                        "Define each Agent's responsibility, input, output, Tool permission, and termination condition.",
                    ))
                if not handoffs:
                    diagnostics.append(diagnostic(
                        artifact,
                        "MULTI_AGENT_HANDOFF_MISSING",
                        "error",
                        "协作合同 / Handoff",
                        "Multi-Agent is selected but no Handoff Contract is present.",
                        "Add a Handoff Contract and make its ownership and failure behavior explicit.",
                    ))
        if artifact.kind == "release-gate":
            evidence_table = table_for_section(artifact, ("Evidence Checklist",))
            if evidence_table:
                for row in meaningful_rows(evidence_table):
                    gate = normalize(cell_by_headers(row, evidence_table.headers, ("Gate",)))
                    evidence = cell_by_headers(row, evidence_table.headers, ("当前证据", "Evidence"))
                    evidence_target = local_reference_target(evidence)
                    checks_contract_evidence = any(
                        marker in gate
                        for marker in ("agent contract", "multi-agent", "multi agent", "eval")
                    )
                    looks_like_path = "/" in evidence_target or bool(re.search(r"\.(?:md|json|jsonl|txt|log)$", evidence_target, re.IGNORECASE))
                    if (
                        checks_contract_evidence
                        and is_meaningful(evidence)
                        and looks_like_path
                        and "://" not in evidence_target
                    ):
                        resolved_evidence = (artifact.path.parent / evidence_target).resolve()
                        if not is_within(resolved_evidence, artifact.root):
                            diagnostics.append(diagnostic(
                                artifact,
                                "RELEASE_EVIDENCE_OUTSIDE_TARGET",
                                "error",
                                f"Evidence Checklist / {gate}",
                                f"Release evidence path '{evidence}' resolves outside the validation root.",
                                "Move the evidence under the project root or identify an external authority URL.",
                            ))
                        elif not resolved_evidence.exists():
                            diagnostics.append(diagnostic(
                                artifact,
                                "RELEASE_EVIDENCE_PATH_MISSING",
                                "warning",
                                f"Evidence Checklist / {gate}",
                                f"Release evidence path '{evidence}' cannot be resolved locally.",
                                "Fix the path or identify an externally resolvable evidence authority.",
                            ))
    return diagnostics


def validate_path(target: Path | str) -> ValidationReport:
    requested_path = Path(target).expanduser().absolute()
    if requested_path.is_symlink():
        raise ValidationInputError(f"refusing symbolic link: {requested_path}")
    target_path = requested_path.resolve()
    if not target_path.exists():
        raise ValidationInputError(f"path does not exist: {target_path}")
    scanned_files, artifacts = discover_artifacts(target_path)
    diagnostics: list[Diagnostic] = []
    for artifact in artifacts:
        diagnostics.extend(validate_common_structure(artifact))
        if artifact.kind == "project-state":
            diagnostics.extend(validate_project_state(artifact))
    diagnostics.extend(validate_contract_consistency(artifacts))
    ordered = tuple(sorted(
        diagnostics,
        key=lambda item: (item.path, {"error": 0, "warning": 1, "info": 2}[item.severity], item.code, item.location),
    ))
    return ValidationReport(
        target=str(target_path),
        scanned_files=scanned_files,
        artifacts=artifacts,
        diagnostics=ordered,
    )


def render_text(report: ValidationReport) -> str:
    lines = [
        f"Validated {report.summary['recognized_artifacts']} artifact(s) from {report.summary['scanned_files']} Markdown file(s).",
        f"Errors: {report.summary['errors']}  Warnings: {report.summary['warnings']}  Info: {report.summary['info']}",
    ]
    for item in report.diagnostics:
        lines.extend((
            "",
            f"[{item.severity.upper()}] {item.code} {item.path} :: {item.location}",
            item.message,
            f"Fix: {item.remediation}",
        ))
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate Agent Product OS artifacts without judging business correctness.",
    )
    parser.add_argument("path", help="Project directory or one Markdown artifact")
    parser.add_argument("--format", choices=("text", "json"), default="text", dest="output_format")
    parser.add_argument("--strict", action="store_true", help="Return exit 1 when warnings exist")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        report = validate_path(args.path)
    except ValidationInputError as error:
        print(f"validation input error: {error}", file=sys.stderr)
        return 2
    if args.output_format == "json":
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(render_text(report))
    if report.summary["errors"]:
        return 1
    if args.strict and report.summary["warnings"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
