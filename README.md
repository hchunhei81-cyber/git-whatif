# git-whatif

**The Counterfactual Architecture Simulator for AI Coding Agents.**

> *Every `git commit` collapses a quantum superposition of architectures into one timeline. `git-whatif` peeks into the branch you never merged.*

[![Agent Skill Standard](https://img.shields.io/badge/Agent%20Skill-SKILL.md-blue)](#installation)
[![Zero Dependencies](https://img.shields.io/badge/Python-stdlib%20only-green)](#scanner-cli)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Why `git-whatif`?

Every engineering team carries ghosts in its `git log`:
- *"What if we had picked PostgreSQL instead of MongoDB three months ago?"*
- *"What if we had stayed a modular monolith instead of splitting into six microservices?"*
- *"What if we had dropped our ORM for raw SQL before checkout got slow?"*

Ask a normal LLM those questions and it hands you a generic blog post about pros and cons. **`git-whatif`** refuses to guess. It scans your real commit history, dependency manifests, hotspots, and function signatures—then generates a grounded **Parallel Universe Simulation Report** complete with real file names, Anchor Commit SHAs, a 5-dimension trade-off matrix, and pseudocode diffs.

---

## Quick Install

Install `git-whatif` for **Claude Code**, **Cursor**, and **Google Antigravity** in one command:

```bash
curl -fsSL https://raw.githubusercontent.com/hchunhei81-cyber/git-whatif/main/install.sh | bash
```

Or clone and run locally:

```bash
git clone https://github.com/hchunhei81-cyber/git-whatif.git && cd git-whatif
./install.sh --all              # Install globally to all 3 tools
./install.sh --claude           # Claude Code (~/.claude/skills/git-whatif)
./install.sh --cursor --project # Cursor (./.cursor/skills/git-whatif)
./install.sh --antigravity      # Antigravity (~/.gemini/config/skills/git-whatif)
./install.sh                    # Interactive menu
```

No `npm install`. No `pip install`. Just `SKILL.md` and a zero-dependency Python 3 script.

---

## What's New in v2.0

- **Archaeology Blind-Box Mode (`--surprise-me`):** Don't know what to ask? Let `scan_decisions.py` hunt for high-rework files (`fix`/`revert`/`hotfix`) and late-night large commits (`23:00–05:59`), then automatically simulate the riskiest fork in your repo.
- **Dual-Timeline Mermaid Visuals:** Every report opens with side-by-side `Reality Timeline` vs `What-If Timeline` Mermaid architecture diagrams.
- **Timeline Convergence Plan:** If the parallel universe wins decisively, the report ends with a concrete 3-phase incremental migration roadmap—no "just rewrite it" fantasies.

## Usage

Inside any Git repository, ask your AI assistant:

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

**RFC Mode (`--mode=rfc`):** writes the report as a welcoming, open-minded maintainer RFC (with *Open Questions* and *Drawbacks*) and ends with a **Good First Milestones** PR claim list that slices a big refactor into small, claimable steps for community contributors.

The agent will automatically run `scripts/scan_decisions.py`, locate your **Anchor Commit**, inspect relevant source files (read-only), render dual-timeline Mermaid diagrams, and output a structured `WHATIF_REPORT.md`.

---

## Demo Output

> **Prompt:** *"What if we had kept `novacart-backend` as a modular monolith instead of splitting into 6 microservices?"*
> **Anchor Commit:** `a4f92c1` — *"feat: split cart, order, and inventory into separate services"* (2026-06-14)

| Dimension | Branch A (Microservices — Reality) | Branch B (Modular Monolith — Counterfactual) | Verdict |
| :--- | :--- | :--- | :--- |
| **Code Complexity** | 6 repos/services, gRPC proto stubs, `OrderSagaOrchestrator` compensation logic across `services/order/saga.ts` | Single `src/modules/` tree; `checkout()` wraps cart + inventory in one DB transaction | **Branch B (-42% boilerplate)** |
| **Development Velocity** | Adding `couponCode` requires touching 3 services + proto regen + staging deploy order | 1 PR, 1 migration, 1 `vitest` run (~4 sec local feedback) | **Branch B (2.3x faster)** |
| **Performance Bottlenecks** | 4 network hops per `POST /v1/checkout` (~38ms p95 internal RPC overhead) | In-process calls + single `BEGIN/COMMIT` (~6ms p95 internal overhead) | **Branch B (lower latency)** |
| **Tech Debt & Maintenance** | Partial failures leave orphaned reservations requiring `jobs/reconcile_stock.ts` | Zero distributed transactions; future bottleneck is single-DB write contention above ~5k TPS | **Branch B (for current scale)** |
| **Team Cognitive Load** | New hires need Docker Compose (9 containers), Envoy config, and Jaeger tracing just to debug checkout | Run `pnpm dev` and set a breakpoint in `src/modules/order/service.ts` | **Branch B (dramatically lower)** |

**Executive Verdict:** For a 6-engineer team at ~180 RPS peak, splitting into 6 microservices at `a4f92c1` traded a **single future scaling problem** for **five present-day distributed systems taxes**. See the full report in [`examples/sample-report.md`](examples/sample-report.md).

---

## Scanner CLI

You can also run the bundled zero-dependency scanner directly to preview what your agent sees:

```bash
python3 scripts/scan_decisions.py --repo /path/to/your/repo --max-commits 200 --top 10
```

It returns a compact JSON summary containing:
- Detected manifests (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `docker-compose.yml`, etc.)
- Top high-churn hotspot files
- Scored architectural **fork points** (commits that touch manifests, match migration keywords, or introduce large diffs)

---

## Repository Structure

```text
git-whatif/
├── SKILL.md                  # Standard Agent Skill definition & 5-step workflow
├── scripts/
│   └── scan_decisions.py     # Zero-dependency Git history & fork-point scanner
├── examples/
│   └── sample-report.md      # Full production-grade simulation report example
├── README.md                 # You are here
├── LICENSE                   # MIT License
└── .gitignore
```

---

## 中文简介

**`git-whatif`** 是一个专为 Claude Code、Cursor、Codex 等 AI 编程助手打造的标准化 **Agent Skill（代码库平行宇宙推演器）**。

它不会输出空洞的架构八股文，而是通过只读扫描你的 Git 提交历史、依赖清单和核心代码，定位真实的 **Anchor Commit（分叉锚点）**，针对你的假设性问题（例如“如果当初用单体架构代替微服务？”、“如果 3 个月前选了 PostgreSQL 而不是 MongoDB？”），从 **代码复杂度、开发速度、性能瓶颈、技术债/维护成本、团队认知负担** 五个维度给出硬核对比与伪代码 Diff 报告。

**一行安装（Claude Code）：**
```bash
git clone https://github.com/your-org/git-whatif.git ~/.claude/skills/git-whatif
```

---

## License

MIT © 2026 novarift1
