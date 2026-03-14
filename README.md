
## 🚀 Overview

follows a **Delegation-First** pattern. The Orchestrator never executes—it only detects phase, routes to agents, and synthesizes results. All state operations are managed directly by the Orchestrator via `plan.yaml`.

```text
┌─────────────────────────────────────────────────────────────────┐
│                         USER GOAL                               │
└──────────────────────────────┬──────────────────────────────────┘
                               ▼
┌──────────────────────────────────────────────────────────────────┐
│                      ORCHESTRATOR                               │
│  • Phase Detection    • Route to agents (runSubagent)          │
│  • Synthesize results • Manage plan.yaml state                │
│  • Manage todos       • Never execute directly                  │
└──────────────────────────────┬───────────────────────────────────┘
                               │
        ┌──────────────────────┼──────────────────────┐
        ▼                      ▼                      ▼
┌───────────────────┐  ┌───────────────────┐  ┌───────────────────┐
│  RESEARCHER       │  │    PLANNER        │  │  (other agents)   │
│  (Phase 1)        │  │  (Phase 2)        │  │  (Phase 3)        │
│  Focus areas      │  │  DAG + Pre-mortem │  │  Execute tasks    │
└───────────────────┘  └───────────────────┘  └───────────────────┘
                                    ▼
                          ┌────────────────────────┐
                          │  plan.yaml             │
                          │  (Task DAG + State)    │
                          └────────────────────────┘
```

---

## 🤖 Agent Roles

| Agent | Role | Primary Responsibility |
| :------------------------- | :--- | :-------------------------------------------------------------------------------------------- |
| `orchestrator` | ORCHESTRATOR | Team Lead - Coordinate workflow with energetic announcements. Detect phase → Route to agents → Synthesize results. Manage plan.yaml state and todos. Never execute. |
| `researcher` | RESEARCHER | Explore codebase, identify patterns, map dependencies. Deliver structured findings in YAML. Never implement. |
| `planner` | PLANNER | Design DAG-based plans, decompose tasks, identify failure modes. Create plan.yaml. Never implement. |
| `implementer` | IMPLEMENTER | Write code using TDD. Follow plan specifications. Ensure tests pass. Never review. |
| `browser-tester` | BROWSER TESTER | Run E2E scenarios in browser (Chrome DevTools MCP, Playwright, Agent Browser). Verify UI/UX, accessibility. Deliver test results. Never implement. |
| `devops` | DEVOPS | Deploy infrastructure, manage CI/CD, configure containers. Ensure idempotency. Never implement. |
| `reviewer` | REVIEWER | Scan for security issues, detect secrets, verify PRD compliance. Deliver audit report. Never implement. |
| `documentation-writer` | DOCUMENTATION WRITER | Write technical docs, generate diagrams, maintain code-documentation parity. Never implement. |

---

## 🔄 Core Workflow

The Orchestrator follows a **4-Phase** workflow:

### Phase Detection (Automatic)

| Current State | Next Phase |
| :------------ | :--------- |
| No plan exists | Phase 1: Research |
| Plan + user feedback | Phase 2: Planning |
| Plan + pending tasks | Phase 3: Execution Loop |
| All tasks complete/blocked | Phase 4: Summary |

### Phase 1: Research

- Orchestrator detects complexity (simple/medium/complex)
- Identifies focus areas from user goal
- Delegates to researcher (up to 4 concurrent) per focus area
- Output: `docs/plan/{plan_id}/research_findings_{focus_area}.yaml`

### Phase 2: Planning

- **Complex tasks**: Delegates to planner 3x (variants a/b/c), selects best
- **Simple/Medium**: Delegates to planner once
- Validates against existing PRD
- Output: `docs/plan/{plan_id}/plan.yaml` with DAG tasks and waves

### Phase 3: Execution Loop

- Reads plan.yaml, gets pending tasks (dependencies=completed)
- Executes in waves (wave 1 first, wave 2 after wave 1 completes, etc.)
- Up to 4 agents work in parallel per wave
- Contracts presented for verification (wave > 1)
- Loops until all tasks done or blocked

### Phase 4: Summary

- Presents status, summary, next steps
- User feedback routes back to Phase 2: Planning

---
