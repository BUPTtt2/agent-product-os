const stages = {
  problem: {
    route: "validate-problem",
    title: "这个问题真的值得用 AI 解决吗？",
    question: "先确认目标用户、任务、当前替代方案、损失和最便宜的证伪方法。",
    artifact: "Problem Brief",
    gate: "Problem-Solution Fit",
    deferred: "Agent 架构与实现",
    link: "../01-product/01-problem-discovery.md",
  },
  capability: {
    route: "define-capability",
    title: "系统能稳定承诺什么，必须拒绝什么？",
    question: "同时检查场景、数据覆盖、模型基线、Tool、体验降级、安全与经济约束。",
    artifact: "Capability Boundary",
    gate: "Capability Feasibility",
    deferred: "超出边界的自动化",
    link: "../01-product/02-feasibility-and-boundaries.md",
  },
  experience: {
    route: "design-experience",
    title: "用户如何理解、纠正和接管 AI？",
    question: "设计等待、审批、部分成功、失败、恢复、取消和人工接管状态。",
    artifact: "Experience State Map",
    gate: "Product & UX",
    deferred: "只设计成功状态",
    link: "../01-product/03-product-experience.md",
  },
  agent: {
    route: "design-agent",
    title: "一个 Agent 的决策与终止边界是什么？",
    question: "明确 Goal、Loop、Context、State、Memory、Guardrail、预算、Trace 与终止条件。",
    artifact: "Agent Contract",
    gate: "Agent Architecture",
    deferred: "无证据的 Multi-Agent",
    link: "../02-agent-engineering/01-agent-runtime.md",
  },
  tool: {
    route: "design-tool",
    title: "模型通过什么受控接口影响世界？",
    question: "定义 Schema、权限、副作用、幂等、超时、重试、错误分类、审计和回滚。",
    artifact: "Tool Contract",
    gate: "Agent Architecture",
    deferred: "直接暴露底层系统",
    link: "../02-agent-engineering/02-tools-context-state-memory.md",
  },
  multi: {
    route: "design-multi-agent",
    title: "为什么不能继续使用单 Agent 或 Workflow？",
    question: "只有结构性拆分边界成立，并且对照 Eval 优于简单基线，才增加协作复杂度。",
    artifact: "Multi-Agent Decision",
    gate: "Multi-Agent Necessity",
    deferred: "按部门角色机械拆 Agent",
    link: "../02-agent-engineering/03-multi-agent.md",
  },
  implement: {
    route: "implement-with-coding-agent",
    title: "设计如何变成真实可体验的纵向闭环？",
    question: "从权威需求追到源码、真实集成、运行路径和用户可见结果，逐项更新成熟度。",
    artifact: "Implementation Coverage",
    gate: "Implementation",
    deferred: "用测试数量代替业务闭环",
    link: "../03-delivery/01-coding-agent-delivery.md",
  },
  eval: {
    route: "evaluate-agent",
    title: "什么证据说明能力稳定而不是偶然成功？",
    question: "建立代表性数据切片、简单基线、指标、Grader、版本维度、阈值和回归策略。",
    artifact: "Eval Plan",
    gate: "Release Candidate",
    deferred: "只挑成功样本演示",
    link: "../03-delivery/02-evals.md",
  },
  release: {
    route: "release-operate",
    title: "它能安全发布、回滚、观测并持续学习吗？",
    question: "核对 SLO、告警、灰度、回滚、Fallback、Owner、隐私、成本和生产反馈。",
    artifact: "Release Gate",
    gate: "Production Learning",
    deferred: "把部署成功当作产品成功",
    link: "../03-delivery/03-production-reliability.md",
  },
  debug: {
    route: "debug-failure",
    title: "失败属于哪一层，如何证明根因已经消失？",
    question: "从可复现症状开始定位产品、模型、Context、Tool、编排、数据或运行层，再建立回归证据。",
    artifact: "Failure Record",
    gate: "Root Cause and Regression",
    deferred: "靠增加 Prompt 掩盖根因",
    link: "../04-playbooks/05-debugging-decision-trees.md",
  },
};

const buttons = [...document.querySelectorAll("[data-stage]")];
const fields = {
  route: document.querySelector("#stage-route"),
  title: document.querySelector("#stage-title"),
  question: document.querySelector("#stage-question"),
  artifact: document.querySelector("#stage-artifact"),
  gate: document.querySelector("#stage-gate"),
  deferred: document.querySelector("#stage-deferred"),
  link: document.querySelector("#stage-link"),
};

function selectStage(stageName, moveFocus = false) {
  const stage = stages[stageName];
  if (!stage) return;
  buttons.forEach((button) => {
    const selected = button.dataset.stage === stageName;
    button.setAttribute("aria-pressed", String(selected));
    if (selected && moveFocus) button.focus();
  });
  fields.route.textContent = stage.route;
  fields.title.textContent = stage.title;
  fields.question.textContent = stage.question;
  fields.artifact.textContent = stage.artifact;
  fields.gate.textContent = stage.gate;
  fields.deferred.textContent = stage.deferred;
  fields.link.href = stage.link;
}

buttons.forEach((button, index) => {
  button.addEventListener("click", () => selectStage(button.dataset.stage));
  button.addEventListener("keydown", (event) => {
    if (!["ArrowDown", "ArrowRight", "ArrowUp", "ArrowLeft"].includes(event.key)) return;
    event.preventDefault();
    const direction = ["ArrowDown", "ArrowRight"].includes(event.key) ? 1 : -1;
    const nextIndex = (index + direction + buttons.length) % buttons.length;
    selectStage(buttons[nextIndex].dataset.stage, true);
  });
});

document.querySelectorAll("[data-copy]").forEach((button) => {
  button.addEventListener("click", async () => {
    const target = document.getElementById(button.dataset.copy);
    if (!target) return;
    try {
      await navigator.clipboard.writeText(target.textContent.trim());
      button.textContent = "已复制";
    } catch {
      button.textContent = "请手动复制";
    }
    window.setTimeout(() => { button.textContent = "复制命令"; }, 1600);
  });
});
