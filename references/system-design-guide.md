# System Design Guide & Template

Synthesized from Lenciel's *如何写好系统架构文档* (`lenciel.com/2021/01/how-to-write-system-design-docs/`) and Aliyun *如何写软件设计文档* (`developer.aliyun.com/article/9195`).

## Core Philosophy

Software development is a learning process; architecture and code are its byproducts. A System Design Document (SDD) must demonstrate:
1. **Domain Knowledge**: Clear understanding of customer purpose, user stories, key paths, and operational constraints.
2. **Choices & Trade-offs**: Explicit reasoning behind core module decomposition, inter-module communication/APIs, data read/write & persistence strategies, and non-functional trade-offs.

---

## Step-by-Step Authoring Method

### 1. 梳理与澄清系统 (Clarify System: Purpose & Boundaries)
A system is defined by **Purpose**, **Boundaries**, **Modules/Subsystems**, and **Collaboration**.

- **Purpose (目的 — 用户故事 `US-xxx`)**:
  - Structure every User Story in three parts: **角色 (Role: Who)** + **功能 (Function: What & How)** + **价值 (Value: Why)**.
  - Capture end-to-end critical user journeys (prose, table, or Mermaid/UML use-case & sequence diagrams).
- **Boundaries (边界 — Scope & Constraints)**:
  - **Scope (范围)**: Explicitly list In-Scope capabilities and Out-of-Scope exclusions derived from user stories.
  - **Constraints (约束)**: Traffic & data scale (`RPS`/`BPS`, peak concurrency, storage growth, data consistency model), deployment environment, and quality attributes:
    - Performance Efficiency, Compatibility, Availability & Reliability, Security, Maintainability, Portability.
    - Explain CAP / quality trade-offs (e.g., stronger security/encryption vs latency, consistency vs availability).
    - Frame reliability & maintainability as the engineering foundation of user-perceived availability.

### 2. 顶层设计 (Top-Level Design)
Organize the macro architecture into clear layers and explain subsystem collaboration:
- **应用层 (Application Layer)**: Web, App, Mini-program, CLI, SDK, or external client entry points.
- **接入层 (Access Layer)**: API Gateway, load balancing, traffic management, rate limiting, auth termination.
- **服务/子系统层 (Service / Subsystem Layer)**: Business services and shared platform/common services (`Platform Services`), plus synchronous API vs asynchronous event/message boundaries.
- **数据存储/持久化层 (Storage & Persistence Layer)**: Primary-replica databases, object storage, search indexes, and multi-tier caching.

### 3. 核心组件设计 (Core Component Design)
For each major subsystem/component:
- **Responsibilities & Boundaries**: Single responsibility and OOD/domain abstraction.
- **Inter-Module Collaboration**: API contracts or async message schemas/topics.
- **Data Storage & Read/Write Path**: Conceptual schema design, read/write flow, consistency guarantees.

### 4. 瓶颈分析与演进扩展 (Bottlenecks & Scaling Plan)
- Identify current performance, capacity, or security bottlenecks.
- Define staged scaling triggers and mitigations (e.g., read/write splitting, sharding, cache tiering, queue buffering).
- Optimize for the highest ROI at the current business stage rather than over-engineering.

### 5. 核心命题自检 (Core Propositions Checklist)
Before finalizing the SDD for customer review, verify that the document answers all 6 propositions:
1. **Value, composition, boundaries, and constraints** are explicit.
2. **Roles, key user paths, and SLA/SLI/SLO** targets are defined.
3. **Assumptions and preconditions** are stated.
4. **Availability & reliability mechanisms** are concrete:
   - Traffic splitting / routing
   - Caching strategy (Application cache, Database cache, Object/KV cache such as Redis/Memcached)
   - Data placement and retrieval paths
   - System elasticity, failover, and degradation
5. **Security considerations** (authn/authz, transport/storage encryption, abuse protection) are addressed.
6. **External dependencies and risks** have mitigations.

---

## Recommended SDD Markdown Template (`docs/01-system-design.md`)

```markdown
# <Project Name> 系统设计说明书 (System Design Document)

> 状态：待客户确认 / 已确认 | 版本：v1.0

## 1. 系统梳理与澄清
### 1.1 背景与系统价值
### 1.2 客户用途与用户故事 (US-xxx)
| ID | 角色 (Who) | 功能与场景 (What/How) | 业务价值 (Why) | 关键路径优先级 |
|---|---|---|---|---|
| US-001 | ... | ... | ... | P0 |

### 1.3 关键用户路径与 SLA/SLI/SLO
### 1.4 系统边界 (Scope & Constraints)
- **In-Scope**: ...
- **Out-of-Scope**: ...
- **量化约束**: RPS/QPS、并发量、数据量级、一致性要求、部署约束
- **架构特性权衡 (Trade-offs)**: ...

### 1.5 假设、外部依赖与风险

## 2. 顶层架构设计
### 2.1 总体分层视图 (Mermaid 架构图)
- 应用层 / 接入层 / 服务层 (含公共平台服务) / 数据持久化层
### 2.2 子系统协作关系 (API / 消息流转)

## 3. 核心组件设计
### 3.1 <组件/子系统名称>
- 职责边界与领域抽象 (OOD)
- 对外接口 / 消息契约
- 数据读写与持久化方案

## 4. 可用性、安全性与扩展性设计
### 4.1 流量切分与多级缓存设计 (Application / DB / KV Cache)
### 4.2 数据读写与弹性保障 (容灾、降级、限流)
### 4.3 安全性设计
### 4.4 已知瓶颈与阶段性演进路线
```
