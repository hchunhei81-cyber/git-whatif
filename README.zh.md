# git-whatif

[English](README.md) | 简体中文

**面向 AI 编程助手的代码库平行宇宙推演器（Counterfactual Architecture Simulator）。**

> *每一次 `git commit` 都会把架构的量子叠加态坍缩进一条时间线。`git-whatif` 带你窥探那条你从未合并过的分支。*

[![Agent Skill Standard](https://img.shields.io/badge/Agent%20Skill-SKILL.md-blue)](#快速安装)
[![Zero Dependencies](https://img.shields.io/badge/Python-stdlib%20only-green)](#扫描器-cli)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 为什么需要 `git-whatif`？

每个工程团队的 `git log` 里都藏着几个“幽灵”：
- *“如果三个月前我们选了 PostgreSQL 而不是 MongoDB，现在会怎样？”*
- *“如果当初保持模块化单体架构，而不是拆成六个微服务呢？”*
- *“如果在结账接口变慢之前就把 ORM 换成原生 SQL 呢？”*

把这些问题交给普通大模型，你得到的往往是一篇泛泛而谈的优缺点博客。**`git-whatif`** 拒绝空想。它会扫描你真实的提交历史、依赖清单、变更热点和函数签名——然后生成一份有据可查的**《平行宇宙推演报告》**，包含真实文件名、锚点提交（Anchor Commit）SHA、五维权衡矩阵以及伪代码 Diff。

---

## 快速安装

一行命令即可将 `git-whatif` 安装到 **Claude Code**、**Cursor** 和 **Google Antigravity**：

```bash
curl -fsSL https://raw.githubusercontent.com/hchunhei81-cyber/git-whatif/main/install.sh | bash
```

或者克隆仓库后在本地运行：

```bash
git clone https://github.com/hchunhei81-cyber/git-whatif.git && cd git-whatif
./install.sh --all              # 全局安装到全部三个工具
./install.sh --claude           # Claude Code (~/.claude/skills/git-whatif)
./install.sh --cursor --project # Cursor (./.cursor/skills/git-whatif)
./install.sh --antigravity      # Antigravity (~/.gemini/config/skills/git-whatif)
./install.sh                    # 交互式菜单
```

无需 `npm install`，无需 `pip install`。只有一个 `SKILL.md` 和一个零依赖的 Python 3 脚本。

---

## v2.0 新特性

- **自动考古盲盒模式（`--surprise-me`）：** 不知道该问什么？让 `scan_decisions.py` 自动搜寻高返工率文件（`fix`/`revert`/`hotfix`）和深夜突发大改动（`23:00–05:59`），然后自动推演你仓库里最具风险的一次架构分叉。
- **双时间线 Mermaid 视觉对比图：** 每份报告开头都会并排展示 `Reality Timeline`（现实时间线）与 `What-If Timeline`（平行宇宙时间线）的 Mermaid 架构图。
- **跨宇宙跃迁指南（Timeline Convergence Plan）：** 如果平行宇宙方案明显更优，报告末尾会给出一份具体可执行的三阶段渐进式迁移路线图——拒绝“直接重写”的幻想。

## 使用方法

在任意 Git 仓库中，向你的 AI 助手提问：

```text
/git-whatif What if we had used a modular monolith instead of microservices 6 months ago?
```

```text
/git-whatif What if we had chosen PostgreSQL over MongoDB at the initial schema commit?
```

```text
/git-whatif --surprise-me
```

```text
/git-whatif --mode=rfc What if we split core into a plugin architecture?
```

**RFC 模式（`--mode=rfc`）：** 以客观、开放、迎新的开源维护者口吻撰写报告（包含 *Open Questions* 与 *Drawbacks* 章节），并在末尾附带一份 **Good First Milestones** PR 认领清单，将大型重构拆解为适合社区贡献者认领的小步骤。

AI 会自动运行 `scripts/scan_decisions.py`，定位你的 **Anchor Commit（分叉锚点）**，只读检查相关源代码文件，渲染双时间线 Mermaid 图，并输出结构化的 `WHATIF_REPORT.md`。

---

## 演示输出

> **提问：** *"如果我们当初让 `novacart-backend` 保持模块化单体架构，而不是拆成 6 个微服务，会怎样？"*
> **锚点提交：** `a4f92c1` — *"feat: split cart, order, and inventory into separate services"* (2026-06-14)

| 维度 | Branch A（微服务 — 现实） | Branch B（模块化单体 — 平行宇宙） | 结论 |
| :--- | :--- | :--- | :--- |
| **代码复杂度** | 6 个仓库/服务、gRPC proto 存根，以及分散在 `services/order/saga.ts` 中的 `OrderSagaOrchestrator` 补偿逻辑 | 单一 `src/modules/` 目录树；`checkout()` 在一个数据库事务中包裹购物车与库存操作 | **Branch B（样板代码减少 42%）** |
| **开发速度** | 新增 `couponCode` 需要改动 3 个服务 + 重新生成 proto + 按顺序发布预发环境 | 1 个 PR、1 次迁移、1 次 `vitest` 运行（本地反馈约 4 秒） | **Branch B（快 2.3 倍）** |
| **性能瓶颈** | 每次 `POST /v1/checkout` 需要 4 次网络跳数（内部 RPC p95 开销约 38ms） | 进程内直接调用 + 单次 `BEGIN/COMMIT`（内部开销 p95 约 6ms） | **Branch B（延迟更低）** |
| **技术债与维护** | 部分失败会留下孤立的库存预占，需要依赖 `jobs/reconcile_stock.ts` 定时对账 | 无分布式事务；未来的瓶颈在于单库写入争用超过 ~5k TPS 时 | **Branch B（适合当前规模）** |
| **团队认知负担** | 新成员需要启动 Docker Compose（9 个容器）、配置 Envoy 并依赖 Jaeger 链路追踪才能调试结账流程 | 运行 `pnpm dev`，直接在 `src/modules/order/service.ts` 里打断点即可 | **Branch B（显著更低）** |

**核心结论：** 对于一个 6 人工程团队、峰值约 180 RPS 的系统来说，在 `a4f92c1` 拆分为 6 个微服务，相当于用**五个当下就要缴纳的分布式系统税**，去提前换取解决**一个遥远的未来扩容问题**。完整报告请见 [`examples/sample-report.md`](examples/sample-report.md)。

---

## 扫描器 CLI

你也可以直接运行内置的零依赖扫描脚本，提前预览 AI 看到的代码库摘要：

```bash
python3 scripts/scan_decisions.py --repo /path/to/your/repo --max-commits 200 --top 10
```

它会输出一段精简的 JSON 摘要，包含：
- 检测到的依赖与配置文件清单（`package.json`、`pyproject.toml`、`go.mod`、`Cargo.toml`、`docker-compose.yml` 等）
- 变更最频繁的热点文件 Top N
- 经启发式评分后的架构**分叉点（`fork_points`）**（涉及清单文件变更、匹配迁移关键词或包含大额 diff 的提交）

---

## 仓库结构

```text
git-whatif/
├── SKILL.md                  # 标准 Agent Skill 定义与 5 步工作流
├── scripts/
│   └── scan_decisions.py     # 零依赖 Git 历史与分叉点扫描器
├── examples/
│   └── sample-report.md      # 完整的生产级推演报告范例
├── install.sh                # 一键安装脚本（Claude Code / Cursor / Antigravity）
├── README.md                 # 英文说明文档
├── README.zh.md              # 当前中文说明文档
├── LICENSE                   # MIT 协议
└── .gitignore
```

---

## 许可证

MIT © 2026 novarift1
