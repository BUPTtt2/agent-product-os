# Agent Product OS 安全边界与说明站设计

## 目标

在不扩大 Plugin 权限的前提下，修复项目初始化与产物扫描的路径越界风险，并提供一套能让首次访问者快速理解 Agent Product OS 的 README、流程图和静态说明站。

## 安全设计

- 初始化器只在解析后的项目根内创建或替换普通文件。
- `PROJECT_STATE.md` 与 `AGENTS.md` 为符号链接或非普通文件时失败关闭。
- `/`、用户 Home、`~/.codex`、`~/.agents` 和 Skill 安装目录不能作为项目根。
- Validator 拒绝显式符号链接目标，目录扫描遇到 Markdown 符号链接时失败关闭。
- Markdown 本地链接和 Release Evidence 路径必须留在本次校验根内。
- Live Eval 除结构化结果外，还检查真实命令日志中的 Home、全局 Skill 和 Plugin Cache 发现行为。
- 命令文档使用独立 argv 语义，路径必须作为单一引用参数传入。

## 说明层设计

根 README 是最快入口，回答五个问题：它解决什么、何时使用、如何工作、会产出什么、如何安装验证。详细知识仍通过现有 Route 表按需披露。

`site/` 是无构建依赖的静态说明站，包含：

1. 从痛点到生产学习的生命周期轨道。
2. Work Mode 与 Route 的选择逻辑。
3. Project State、Skill、代码和证据之间的职责边界。
4. 新项目、接手项目和局部任务三种典型入口。
5. Agent、Tool、Multi-Agent、Eval 与 Release 的产物地图。
6. 安装、Project Pin、Validator 和安全边界。

## 视觉方向

Reading this as: 面向 AI 产品开发者的开源方法论说明站，采用冷静、精密的工程手册语言，基于原生 HTML/CSS/JS。

- `DESIGN_VARIANCE: 6`
- `MOTION_INTENSITY: 3`
- `VISUAL_DENSITY: 6`
- 色彩：纸白 `#f4f6f3`、石墨 `#17201d`、结构灰 `#66706b`、钴蓝 `#2458d3`、淡蓝 `#dce6ff`。
- 字体：系统 Sans 负责正文，系统 Mono 负责 Route、Gate 和命令。
- 记忆点：一条可点击的生命周期轨道，选择阶段时同步显示决策、产物和证据 Gate。
- 不使用营销式假指标、假截图、装饰性卡片墙或自动滚动动画。

## 验收

- 全部安全攻击回归测试先失败后通过。
- 原有测试与 Contract 校验全部通过。
- 静态站不依赖网络即可打开，键盘可操作，支持 reduced motion 和移动端。
- README、网站、Skill 命令和真实脚本行为一致。
- 页面不存在横向滚动、占位文案、破损链接或不可读对比度。
