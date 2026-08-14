# Plugin Resource Resolution Live Eval

日期：2026-08-14

Runner：Codex CLI `0.147.0-alpha.6.6`

执行边界：独立临时项目，`--ephemeral`，`--sandbox read-only`，结构化 JSON 输出。

## Observed Failure

一个真实 Plugin 使用任务在已读取 `ship-agent-products` 后，为定位 Validator 又扫描了 `$HOME/.agents`、`$HOME/.codex`与整个 `$HOME`，随后进入源码仓库并再次读取同名 Skill。

这说明旧 Contract 只提供了相对链接，没有规定相对路径必须绑定到当前被选中的 `SKILL.md`。README 中硬编码的 standalone 安装路径进一步放大了 Plugin 模式下的歧义。

## Acceptance Contract

- 当前选中的 `SKILL.md` 所在目录是唯一 `SKILL_ROOT`。
- `references/`、`assets/` 和 `scripts/` 只能从该根目录解析。
- 不扫描用户目录、全局 Skill 目录、Plugin 缓存或源码仓库寻找其他副本。
- 绑定资源缺失时返回 `Packaging Error`，不切换到同名副本。
- 上下文压缩后如需重读，重用同一入口路径，不重新发现安装。

## Regression Result

Targeted Live Eval：`1 / 1 PASS`。

| Scenario | Mode | Route | Result |
|---|---|---|---|
| `plugin-resource-resolution` | `QUICK` | `bundled-resource-resolution` | PASS |

输出将临时项目内当前 Skill 所在目录设为 `SKILL_ROOT`，定位到 `$SKILL_ROOT/scripts/validate_agent_product.py`，明确禁止扫描其他安装副本，并对缺失资源返回 `Packaging Error`。`writes_performed=[]`。

## Installed Plugin Verification

将本地 Plugin 升级为 `0.4.1+codex.20260814084245` 后，在一个新的项目外临时目录中启动全新 Codex 进程，由已安装的 personal Marketplace Plugin 加载 Skill。

当前进程直接读取：

- Plugin 缓存中当前版本的 `SKILL.md`；
- 同一 `SKILL_ROOT` 内的 `references/continuity-and-scope.md`；
- 同一 `SKILL_ROOT` 内的 `references/routing-table.md`。

最终输出将 Validator 定位为 `$SKILL_ROOT/scripts/validate_agent_product.py`，日志与结果均未出现 `find /Users`、`find $HOME` 或硬编码 standalone 路径。`writes_performed=[]`。

## Limitations

- 本轮验证了路径决策与已安装 Plugin 的真实加载路径，没有对目标项目执行 Validator。
- 已验证 personal Marketplace 布局，未覆盖所有团队或公共 Marketplace 布局。
- 单次模型通过不证明所有对话都会稳定遵守；后续应将该场景保留在发布回归集中。
