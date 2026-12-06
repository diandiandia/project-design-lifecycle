# project-design-lifecycle

An Antigravity / agent skill for gated, end-to-end software project design and bidirectional requirement traceability—from customer discovery through comprehensive post-development test verification.

## Workflow Overview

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

## Structure

- [`SKILL.md`](./SKILL.md) — Core skill workflow, approval gates, and traceability rules
- [`references/system-design-guide.md`](./references/system-design-guide.md) — System Design guide & template (based on [Lenciel's System Design Docs](https://lenciel.com/2021/01/how-to-write-system-design-docs/))
- [`references/software-design-guide.md`](./references/software-design-guide.md) — Software Design guide & template (based on [Aliyun Software Design Guide](https://developer.aliyun.com/article/9195))
- [`references/requirements-and-test-guide.md`](./references/requirements-and-test-guide.md) — ID conventions, requirement export formats, test requirements, and test execution report template
- [`scripts/verify_traceability.py`](./scripts/verify_traceability.py) — Programmatic coverage & referential integrity checker across stages 4–7

## Traceability Verification

```bash
python3 scripts/verify_traceability.py <docs_dir> --stage auto
```
