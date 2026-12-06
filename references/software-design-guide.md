# Software Design Guide & Template

Synthesized from Aliyun *如何写软件设计文档* (`developer.aliyun.com/article/9195`) with strict requirement traceability (`SYS-REQ` → `MOD`).

## Core Philosophy

Software design translates approved system requirements into concrete software models with these engineering qualities:
- **Flexibility**, **Efficiency**, **Reliability**, **Understandability**, **Maintainability**, **Reusability**, **Adaptability**, **Portability**, **Traceability (可追踪性)**, and **Interoperability**.

Adjust documentation granularity to the project's delivery model and risk profile:
- **Waterfall / High-Assurance (e.g., Finance, Safety-Critical)**: Full detailed design down to class/field/algorithm specs.
- **Iterative / Agile**: Clear architecture views + module high-level design + key interfaces/schemas, paired with automated tests; keep the design doc as a **Living Document** synchronized with code evolution.
- **Rapid Prototyping**: Lightweight behavioral & interface design validated via prototype, then solidified.

---

## Mandatory Traceability Rule: `SYS-REQ` → `MOD`

Every software module (`MOD-xxx`) in the Software Design Document MUST explicitly map to the customer's System Design Requirements (`SYS-REQ-xxx`):
- **Many-to-One / Many-to-Many**: Multiple `SYS-REQ` items commonly map into a single cohesive software module (`MOD-xxx`).
- **100% Coverage**: Every `SYS-REQ-xxx` exported in Stage 3 MUST be assigned to at least one `MOD-xxx`.
- **No Unmotivated Modules**: Every `MOD-xxx` MUST reference at least one `SYS-REQ-xxx` (or explain clearly which cross-cutting non-functional `SYS-REQ` it fulfills).

---

## Required Sections & Views

### 1. 引言与运行环境约束
- Document purpose, project model (Iterative / Waterfall / Prototype), glossary.
- Hardware, OS, runtime, database, middleware, and coding/deployment constraints.

### 2. 功能设计与系统行为 (Functional Design)
- For UI-facing systems: UI/UX prototypes, screen flows, and interaction scenarios.
- For backend/headless/API systems: State machines, behavioral rules, CLI/API interaction flows.

### 3. 总体软件架构视图 (Architecture Views)
Present the software architecture across the five standard views:
1. **逻辑视图 (Logical View)**: Logical layering, core responsibilities, architectural pattern (e.g., Layered, Hexagonal, MVC, Microservices, Event-Driven).
2. **开发视图与技术路线 (Development View & Tech Stack)**: Language, frameworks, repository/package layout, build/dependency rules.
3. **模块视图 (Module View)**: Static module decomposition tree and dependency direction (acyclic).
4. **部署视图 (Deployment View)**: Processes, containers, nodes, network boundaries, runtime topology.
5. **领域模型 (Domain Model)**: Core domain entities, aggregates, value objects, and relationships.

### 4. 系统需求到软件模块映射矩阵 (Traceability Matrix: `SYS-REQ` → `MOD`)
Provide both perspectives so reviewers can verify coverage at a glance:
- **Module-Centric View**: Each `MOD-xxx` lists all `SYS-REQ-xxx` IDs it implements.
- **Requirement-Centric View**: Each `SYS-REQ-xxx` lists its implementing `MOD-xxx` ID(s).

### 5. 模块概要与详细设计 (Module High-Level & Low-Level Design)
For each module `MOD-xxx`:
- **Mapped Requirements**: Explicit list of `SYS-REQ-xxx` IDs.
- **Realization Mechanism**: Core design patterns, concurrency/async model, caching/transaction strategy.
- **Key Classes / Structs (UML Class Diagram)**: Attributes, methods, visibility, collaborations.
- **Core Business Logic & Algorithms**: Flowcharts, UML sequence/interaction diagrams, edge-case rules.
- **Internal & External Interfaces / APIs**: Signatures, request/response schemas, error codes, idempotency/timeouts.
- **Database Design**:
  - Conceptual E-R diagram
  - Physical table schemas (column names, types, nullability, PK/FK, indexes, partitioning/retention)
- **Cross-Cutting Concerns**: Authn/Authz (RBAC/OAuth2), sensitive-field encryption, input validation (SQLi/XSS/SSRF defense), global exception handling, structured logging, circuit-breaking/degradation.

---

## Recommended SWDD Markdown Template (`docs/03-software-design.md`)

```markdown
# <Project Name> 软件设计说明书 (Software Design Document)

> 状态：待用户确认 / 已确认 | 版本：v1.0 | 依据：`02-system-requirements.md`

## 1. 引言与运行环境约束
### 1.1 编写目的与开发模型选择 (瀑布/迭代/原型)
### 1.2 运行环境与技术约束 (硬件/OS/数据库/中间件/规范)

## 2. 功能设计与系统行为
### 2.1 界面原型 / 交互行为说明

## 3. 总体架构设计
### 3.1 架构模式与技术路线选型
### 3.2 逻辑视图
### 3.3 开发视图 (目录与包结构)
### 3.4 模块视图 (模块关系图)
### 3.5 部署视图
### 3.6 领域模型 (Domain Model / E-R)

## 4. 模块与系统设计需求映射矩阵
| 模块 ID | 模块名称 | 职责摘要 | 映射的系统设计需求 (SYS-REQ) |
|---|---|---|---|
| MOD-001 | 用户与鉴权模块 | ... | SYS-REQ-001, SYS-REQ-002, SYS-REQ-008 |

## 5. 模块详细/概要设计
### 5.1 MOD-001: <模块名称>
- **对应系统设计需求**: `SYS-REQ-001`, `SYS-REQ-002`, `SYS-REQ-008`
- **实现机制与设计模式**: ...
- **关键类 / 组件设计 (UML Class Diagram)**: ...
- **核心流程与时序图 (Sequence Diagram)**: ...
- **接口设计 (API / 函数签名与异常定义)**: ...
- **数据表结构设计**: ...
- **安全校验与异常处理细则**: ...

## 6. 全局安全、异常与运维设计
### 6.1 权限控制体系与输入校验规范
### 6.2 全局异常处理、日志与降级容灾
```
