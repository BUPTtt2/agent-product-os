#!/usr/bin/env python3
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "ship-agent-products"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


skill_text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
routing_text = (SKILL / "references" / "routing-table.md").read_text(encoding="utf-8")
evidence_text = (SKILL / "references" / "evidence-and-gates.md").read_text(encoding="utf-8")
output_text = (SKILL / "references" / "output-contract.md").read_text(encoding="utf-8")
state_text = (SKILL / "assets" / "PROJECT_STATE.md").read_text(encoding="utf-8")
report_text = (SKILL / "assets" / "ROUTING_REPORT.md").read_text(encoding="utf-8")
openai_text = (SKILL / "agents" / "openai.yaml").read_text(encoding="utf-8")
validator_path = SKILL / "scripts" / "validate_agent_product.py"
cases = json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))
knowledge_index = json.loads((ROOT / "knowledge-index.json").read_text(encoding="utf-8"))
indexed_routes = {route["intent"] for route in knowledge_index["routes"]}

frontmatter = skill_text.split("---", 2)[1]
keys = re.findall(r"^([a-z_]+):", frontmatter, flags=re.MULTILINE)
require(keys == ["name", "description"], f"unexpected frontmatter keys: {keys}")
require("TODO" not in skill_text, "SKILL.md still contains TODO")
require("$ship-agent-products" in openai_text, "default prompt must name the skill")
description_length = len(re.search(r'short_description: "([^"]+)"', openai_text).group(1))
require(25 <= description_length <= 64, f"short_description length is invalid: {description_length}")

for resource in ["routing-table.md", "evidence-and-gates.md", "output-contract.md"]:
    require(f"references/{resource}" in skill_text, f"SKILL.md does not directly link {resource}")

for case in cases:
    require(case["route"] in routing_text, f"missing route {case['route']}")
    require(case["route"] in indexed_routes, f"knowledge-index missing route {case['route']}")
    require(case["gate"] in routing_text or case["gate"] in evidence_text, f"missing gate {case['gate']}")
    require(case["artifact"] in routing_text or case["artifact"] in output_text, f"missing artifact {case['artifact']}")

for label in ["Current Fact", "Historical Evidence", "Inference", "Unknown"]:
    require(label in evidence_text, f"missing evidence label {label}")

for field in ["当前生命周期阶段", "当前 Gate", "已证实事实", "未验证假设", "下一条最短验证路径", "新对话启动提示"]:
    require(field in state_text, f"PROJECT_STATE missing field {field}")

for field in ["路由结论", "证据缺口", "Gate 判断", "本轮产物", "下一步"]:
    require(field in report_text, f"ROUTING_REPORT missing field {field}")

require("Multi-Agent" in skill_text and "单 Agent" in skill_text, "missing multi-agent necessity guard")
require("真实数据" in skill_text and "不可逆" in skill_text, "missing safety boundary")
require(validator_path.exists(), "operational validator script is missing")
require("scripts/validate_agent_product.py" in skill_text, "SKILL.md does not link the validator")
require("does not imply Gate `PASS`" in skill_text, "SKILL.md must separate structural validity from Gate PASS")
print(f"PASS: {len(cases)} routing cases and skill contract validated")
