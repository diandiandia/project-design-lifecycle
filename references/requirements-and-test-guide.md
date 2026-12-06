# Requirements Export & Test Case Requirements Guide

This guide defines the ID conventions, export rules, and traceability verification for Stages 3, 5, and 6.

## ID Conventions

Use stable, globally unique, machine-parseable IDs across all project documents:

| Artifact | ID Pattern | Example | Source |
|---|---|---|---|
| User Story | `US-NNN` | `US-001` | Customer discovery & SDD (`01-system-design.md`) |
| System Design Requirement | `SYS-REQ-NNN` | `SYS-REQ-001` | Exported from approved SDD (`02-system-requirements.md`) |
| Software Module | `MOD-NNN` | `MOD-001` | Software Design (`03-software-design.md`) |
| Software Design Requirement | `SW-REQ-NNN` | `SW-REQ-001` | Exported from confirmed SWDD (`04-software-requirements.md`) |
| Test Case Requirement | `TC-REQ-NNN` | `TC-REQ-001` | Derived from `SW-REQ` (`05-test-requirements.md`) |

*(Use 3-digit zero-padded numbers `001`..`999`, or 4 digits if a large project exceeds 999 items.)*

---

## Stage 3: Exporting System Design Requirements (`docs/02-system-requirements.md`)

Exported **only after** Customer Approval Gate 1 on `01-system-design.md`.

### Quality Criteria for Each `SYS-REQ-NNN`
- **Atomic**: One testable system capability, constraint, or SLA per requirement.
- **Unambiguous**: Concrete metrics, roles, triggers, and expected system behaviors (avoid vague words like "fast" or "secure"; use `p99 <= 200ms` or `TLS 1.3 + RBAC`).
- **Traceable**: Links back to `US-NNN` and the exact section of `01-system-design.md`.

### Categories
`功能性 (FR)` | `非功能-性能 (NFR-Perf)` | `非功能-可靠性 (NFR-Rel)` | `非功能-安全 (NFR-Sec)` | `接口/协议 (IF)` | `数据/约束 (CON)`

### Table Format (`02-system-requirements.md`)
```markdown
# 系统设计需求规格 (System Design Requirements)

> 来源：`01-system-design.md`（已获客户确认）

| 需求 ID | 类别 | 需求标题 | 详细描述 (输入/行为/输出/约束) | 验收标准 | 溯源 (US / SDD章节) | 优先级 |
|---|---|---|---|---|---|---|
| SYS-REQ-001 | FR | ... | ... | ... | US-001, §3.1 | P0 |
```

---

## Stage 5: Exporting Software Design Requirements (`docs/04-software-requirements.md`)

Exported **only after** User Approval Gate 2 on `03-software-design.md`.

### Decomposition Rules
- Break down each approved software module (`MOD-NNN`), its interfaces, data schemas, business rules, validation rules, error handling, and NFR mechanisms into concrete, implementation-ready `SW-REQ-NNN` items.
- **Completeness**: Every `SYS-REQ-NNN` must refine into `>= 1` `SW-REQ-NNN`.
- **Traceability**: Every `SW-REQ-NNN` must cite its owning `MOD-NNN` AND its parent `SYS-REQ-NNN` ID(s).

### Table Format (`04-software-requirements.md`)
```markdown
# 软件设计需求规格 (Software Design Requirements)

> 来源：`03-software-design.md`（已获用户确认）

| 软件需求 ID | 所属模块 (MOD) | 对应系统需求 (SYS-REQ) | 需求类型 | 详细规格 (接口/数据结构/逻辑/异常/安全) | 实现验证要点 |
|---|---|---|---|---|---|
| SW-REQ-001 | MOD-001 | SYS-REQ-001 | 接口逻辑 | ... | ... |
```

---

## Stage 6: Writing Test Case Requirements (`docs/05-test-requirements.md`)

### Coverage Rules
- **100% `SW-REQ` Coverage**: Every `SW-REQ-NNN` MUST map to at least one `TC-REQ-NNN`.
- **Scenario Completeness**: For each `SW-REQ-NNN`, consider:
  - Normal / happy path
  - Boundary / edge values (empty, min/max, concurrency, pagination)
  - Failure / exception / invalid input / permission denied paths
  - Non-functional checks (latency, throughput, retry, failover, security controls) when applicable

### Table Format (`05-test-requirements.md`)
```markdown
# 测试用例需求规格 (Test Case Requirements)

> 来源：`04-software-requirements.md`

| 测试需求 ID | 对应软件需求 (SW-REQ) | 所属模块 (MOD) | 关联系统需求 (SYS-REQ) | 测试层级 | 测试场景与前置条件 | 测试输入/操作 | 预期结果与断言 |
|---|---|---|---|---|---|---|---|
| TC-REQ-001 | SW-REQ-001 | MOD-001 | SYS-REQ-001 | 单元测试 / 集成测试 / 系统测试 / 性能测试 / 安全测试 | ... | ... | ... |
```

### End-to-End Traceability Matrix (`05-test-requirements.md` Appendix)
Include a consolidated matrix summarizing the full chain:
`US-xxx → SYS-REQ-xxx → MOD-xxx → SW-REQ-xxx → TC-REQ-xxx`
and run `scripts/verify_traceability.py <docs_dir> --stage 6` to mathematically confirm 100% coverage and zero broken links.

---

## Stage 7: Comprehensive Test Execution After Development (`docs/06-test-execution-report.md`)

Once software development is completed, **all test cases corresponding to every `TC-REQ-NNN` MUST be executed** to verify the implementation comprehensively:
- **Zero Skipped Requirements**: Every `TC-REQ-NNN` defined in `05-test-requirements.md` must map to concrete test case(s) (automated test functions/scripts or documented manual verification steps) and be executed after the final code edit.
- **Full Scope**: Cover unit tests, integration tests, system/E2E tests, error/boundary cases, and applicable security/performance checks.
- **Fix-and-Retest**: Any `FAIL` status blocks completion; fix the root cause in code or design (updating living design docs if architecture changed) and re-run tests until `PASS`.

### Table Format (`06-test-execution-report.md`)
```markdown
# 全面测试执行与验收报告 (Test Execution Report)

> 依据：`05-test-requirements.md` | 构建/提交版本：`<commit/tag>`

| 测试需求 ID | 对应软件需求 (SW-REQ) | 测试用例/脚本路径 | 测试层级 | 执行状态 | 实测结果与证据摘要 |
|---|---|---|---|---|---|
| TC-REQ-001 | SW-REQ-001 | `tests/test_auth.py::test_login_success` | 单元测试 | PASS | pytest 全部通过 (exit 0) |
```

Run `scripts/verify_traceability.py <docs_dir> --stage 7` to confirm 100% of `TC-REQ-NNN` items have executed and passed.
