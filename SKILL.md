---
name: project-design-lifecycle
description: >-
  Guides end-to-end project design and requirement traceability from customer
  discovery through test execution. Use this skill whenever starting a new
  software project or major subsystem that needs: (1) understanding customer
  purpose and constraints, (2) writing a System Design Document with customer
  approval, (3) exporting System Design Requirements (SYS-REQ), (4) writing a
  Software Design Document mapping modules to SYS-REQs with user approval,
  (5) exporting Software Design Requirements (SW-REQ), (6) writing Test Case
  Requirements (TC-REQ) covering every SW-REQ, and (7) comprehensively testing
  the completed software against all test cases derived from TC-REQs.
---

# Project Design & Traceability Lifecycle

This skill enforces a gated, requirements-traceable engineering workflow from customer intent to final test verification:

```text
[1. 理解客户用途] ──▶ [2. 编写系统设计] ──▶ 🛑 Gate 1: 客户确认系统设计
                                                     │
                                                     ▼
[4. 编写软件设计 (MOD↔SYS-REQ)] ◀── [3. 导出系统设计需求 (SYS-REQ)]
       │
       ▼
🛑 Gate 2: 用户确认软件设计 ──▶ [5. 导出软件设计需求 (SW-REQ)] ──▶ [6. 编写测试用例需求 (TC-REQ)]
                                                                       │
                                                                       ▼
                                                        [7. 软件开发与测试用例全面测试]
```

**Default Output Directory**: `<workspace>/docs/` (or the user-specified path):
1. `01-system-design.md` — 系统设计说明书
2. `02-system-requirements.md` — 系统设计需求 (`SYS-REQ-NNN`)
3. `03-software-design.md` — 软件设计说明书 (`MOD-NNN` ↔ `SYS-REQ-NNN`)
4. `04-software-requirements.md` — 软件设计需求 (`SW-REQ-NNN`)
5. `05-test-requirements.md` — 测试用例需求 (`TC-REQ-NNN`)
6. `06-test-execution-report.md` — 全面测试执行与验收报告 (`TC-REQ-NNN` 实测结果)

---

## Mandatory Rules

1. **Never bypass approval gates**:
   - **Gate 1**: Stop after Stage 2 and obtain explicit customer/user approval of `01-system-design.md` before exporting `SYS-REQ` or starting Software Design.
   - **Gate 2**: Stop after Stage 4 and obtain explicit user confirmation of `03-software-design.md` before exporting `SW-REQ` or writing Test Case Requirements.
2. **Enforce N:1 / N:M Traceability**:
   - Multiple `SYS-REQ-NNN` items may map to one cohesive software module `MOD-NNN`.
   - Every `SYS-REQ-NNN` must be covered by `>= 1` `MOD-NNN`, and every `MOD-NNN` must map to `>= 1` `SYS-REQ-NNN`.
   - Every `SYS-REQ-NNN` must refine into `>= 1` `SW-REQ-NNN`.
   - Every `SW-REQ-NNN` must have `>= 1` `TC-REQ-NNN`.
   - After implementation completes, every `TC-REQ-NNN` must be implemented as concrete test case(s) and **pass comprehensive testing** before delivery.
3. **Verify programmatically**: Run [verify_traceability.py](./scripts/verify_traceability.py) after Stages 4, 5, 6, and 7.

---

## Workflow Execution

### Stage 1: 理解客户用途 (Customer Discovery)
Before drafting any design, clarify and confirm with the customer/user:
- **Purpose (目的)**: Who are the roles, what do they do, and what business value does it create? Capture as structured User Stories (`US-001`, `US-002`, ...).
- **Scope & Constraints (边界与约束)**: In-scope vs out-of-scope, expected traffic/data scale (`RPS`/`BPS`, data volume), consistency, SLA/SLO, security/compliance, and deployment environment.
- **External Dependencies & Assumptions**: Third-party APIs, legacy systems, hardware, or organizational constraints.

If key information is missing or ambiguous, ask focused clarification questions before writing Stage 2.

### Stage 2: 编写系统设计 (System Design Document)
Read [System Design Guide](./references/system-design-guide.md) and write `docs/01-system-design.md`.
- Cover: System Clarification (`US-xxx`, Scope, Constraints, Trade-offs), Top-Level Design (Application, Access, Service/Platform, Persistence layers), Core Component Design (OOD, DB schema concepts, API/message contracts), Bottlenecks & Scaling Plan, and the 6 Core Propositions (value/boundaries, SLA/SLI/SLO, assumptions, availability/reliability/caching/elasticity, security, external risks).

> **🛑 Gate 1 — 客户确认系统设计**
> Present `01-system-design.md` summary (architecture choices, trade-offs, boundaries, SLA) and ask the customer/user to approve or request revisions. Iterate on `01-system-design.md` until explicitly approved.

### Stage 3: 导出系统设计需求 (Export `SYS-REQ`)
Read [Requirements & Test Guide](./references/requirements-and-test-guide.md) and generate `docs/02-system-requirements.md`.
- Decompose the approved system design into atomic, verifiable `SYS-REQ-NNN` rows in a Markdown table (`FR`, `NFR-Perf`, `NFR-Rel`, `NFR-Sec`, `IF`, `CON`), each citing its source `US-NNN` and SDD section.

### Stage 4: 编写软件设计 (Software Design Document)
Read [Software Design Guide](./references/software-design-guide.md) and write `docs/03-software-design.md`.
- Choose appropriate granularity for the project model (Waterfall / Iterative / Rapid Prototype).
- Present Architecture Views (Logical, Development/Tech Stack, Module, Deployment, Domain Model), Functional/UI/Behavioral design, Module High-Level/Low-Level design (UML class/sequence diagrams, API signatures, E-R + physical DB tables, security & exception handling).
- **Mandatory Mapping Table**: Include a `MOD-NNN` ↔ `SYS-REQ-NNN` mapping table showing which system requirements each software module fulfills (typically multiple `SYS-REQ` per `MOD`).
- Run validation before requesting Gate 2 review:
  ```bash
  python3 <skill_dir>/scripts/verify_traceability.py <docs_dir> --stage 4
  ```

> **🛑 Gate 2 — 用户确认软件设计**
> Present `03-software-design.md` and the `MOD` ↔ `SYS-REQ` mapping coverage result. Wait for explicit user confirmation that the software design has no issues before proceeding.

### Stage 5: 导出软件设计需求 (Export `SW-REQ`)
Follow [Requirements & Test Guide](./references/requirements-and-test-guide.md) to generate `docs/04-software-requirements.md`.
- Refine every confirmed module, interface, schema, validation rule, error path, and security/NFR control into concrete `SW-REQ-NNN` rows, each citing its owning `MOD-NNN` and parent `SYS-REQ-NNN`.
- Validate Stage 5 traceability:
  ```bash
  python3 <skill_dir>/scripts/verify_traceability.py <docs_dir> --stage 5
  ```

### Stage 6: 编写测试用例需求 (Write `TC-REQ`)
Follow [Requirements & Test Guide](./references/requirements-and-test-guide.md) to generate `docs/05-test-requirements.md`.
- Derive `TC-REQ-NNN` rows covering happy paths, boundaries, failure/exception paths, security, and performance so **every `SW-REQ-NNN` has at least one corresponding `TC-REQ-NNN`**.
- Append a consolidated End-to-End Traceability Matrix (`US` → `SYS-REQ` → `MOD` → `SW-REQ` → `TC-REQ`).
- Validate full Stage 6 traceability:
  ```bash
  python3 <skill_dir>/scripts/verify_traceability.py <docs_dir> --stage 6
  ```

### Stage 7: 软件开发与测试用例全面测试 (Implementation & Comprehensive Testing)
Follow [Requirements & Test Guide](./references/requirements-and-test-guide.md) during and after software implementation:
- Implement all modules (`MOD-NNN`) and software requirements (`SW-REQ-NNN`) per `03-software-design.md` and `04-software-requirements.md`, and materialize every `TC-REQ-NNN` into executable automated/manual test cases (unit, integration, system/E2E, boundary, exception, security, and performance tests).
- **Mandatory Post-Development Gate**: Once software development is complete, run a **comprehensive test pass** executing all test cases covering every `TC-REQ-NNN`—do not mark the project complete with unexecuted, skipped, or failing test requirements.
- Record actual commands, test case mappings, and observed results in `docs/06-test-execution-report.md` (`PASS` / `FAIL`). If any test fails, fix the defect and re-run the affected suite and regression tests until all `TC-REQ-NNN` pass.
- Validate full Stage 7 execution coverage:
  ```bash
  python3 <skill_dir>/scripts/verify_traceability.py <docs_dir> --stage 7
  ```
