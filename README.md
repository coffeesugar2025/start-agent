

## 1. Agent 核心架构

| 能力方向 | 需要掌握的内容 |
| ---- | ---- |
| Agent Loop | Observe → Think → Act → Observe |
| 推理与规划 | ReAct、Planning、Plan-and-Solve |
| Tool Calling | 工具注册、参数校验、工具路由 |
| Agent Workflow | Workflow、Graph、State Machine |
| Multi-Agent | Supervisor、SubAgent、协作与任务委派 |
| Memory | 短期记忆、长期记忆、用户记忆 |
| Context Engineering | 上下文构建、压缩、Token 预算 |
| Human-in-the-loop | 人工审批、人工接管、断点恢复 |
| Skills / MCP | 能力封装、工具协议、外部服务集成 |
| Runtime | 执行循环、任务生命周期、状态管理 |

> 🎯 最终目标：能够独立设计一个 Agent Runtime，而不只是会调用 `create_agent()`

## 2. RAG 与知识工程

| 层级 | 核心能力 |
| ---- | ---- |
| 基础 RAG | 文档解析、Chunk、Embedding、Vector Search |
| 检索优化 | Hybrid Search、Rerank、Query Rewrite |
| 知识管理 | 增量索引、版本管理、更新、删除、权限隔离 |
| 高级检索 | GraphRAG、Knowledge Graph、Text2SQL、Text2Cypher |
| 质量控制 | 引用溯源、召回评估、答案忠实度、幻觉治理 |

> RAG 不是简单地把文档切片后放进向量数据库，而是完整的企业知识处理系统。

**需要熟悉的技术：**
- 向量数据库：Milvus、Qdrant、Chroma、FAISS、Pinecone
- 搜索引擎：Elasticsearch、OpenSearch
- 知识图谱：Neo4j、Graph Database
- 框架：LlamaIndex、LangChain

🎯 **最终目标：** 能够设计企业级知识库，解决知识更新、权限、召回质量和引用可信度问题


## 3. LLM 与模型工程

| 层级 | 核心内容 |
| ---- | ---- |
| 模型接入 | OpenAI、Claude、Gemini、DeepSeek、Qwen、Llama 等 |
| 应用开发 | Prompt、Structured Output、JSON Mode |
| 模型管理 | Model Routing、Fallback、模型切换 |
| 性能优化 | Token 成本、Latency、Batch、缓存 |
| 模型部署 | Ollama、vLLM、SGLang、Xinference |
| 模型微调 | SFT、LoRA、QLoRA、DPO、RLHF |
| 模型压缩 | Quantization、Distillation、Pruning |

> 这部分不要求一开始就训练大模型，但需要具备模型选型、调用、部署和优化能力。

🎯 **最终目标：** 能够根据业务需求选择合适模型，并在成本、延迟、效果之间做工程权衡。
> 模型训练、微调、量化等属于进阶方向，不需要放在 Agent 应用开发的第一阶段。

## 4. 企业级工程能力

| 能力 | 关键技术 |
| ---- | ---- |
| 可靠性 | Retry、Timeout、Fallback、Circuit Breaker |
| 错误恢复 | Checkpoint、Resume、Idempotency |
| 安全 | RBAC、数据隔离、Secret 管理 |
| 权限控制 | Tool Permission、审批机制、审计 |
| 沙箱执行 | Sandbox、Code Interpreter、Harness |
| 长任务 | Async Task、任务持久化、恢复机制 |
| 可观测性 | Trace、Logging、Metrics |
| 性能管理 | 并发、队列、缓存、P95/P99 |
| 部署 | Docker、Kubernetes、CI/CD |

> 这是区分 Demo 开发者和生产级 Agent 工程师的重要部分。

🎯 **最终目标：** Agent 出错时能够恢复，执行危险操作时能够审批，执行过程能够追踪，出现问题能够定位。

## 5. 企业业务系统集成

> 这是 Agent 真正产生商业价值的地方。

| 分类 | 能力要点 |
| ---- | ---- |
| 基础对接能力 | API / RESTful / Webhook |
| MCP 集成 | MCP Server / Client |
| 数据存储 | 数据库读写与事务处理 |
| 身份权限 | 企业认证、授权和身份映射 |
| 文件存储 | 文件系统、对象存储 |
| 业务系统打通 | 邮件、IM、OA、CRM、ERP 等系统集成 |
| 流程对接 | 工作流和审批系统集成 |

**示例场景：**
用户要求查询订单异常，Agent 不仅要能回答，还要能够：
1. 从 ERP 查询订单
2. 从 WMS 查询库存
3. 从 MES 查询生产状态
4. 从知识库检索 SOP
5. 分析异常原因
6. 生成处理建议
7. 经人工批准后执行相关操作
8. 将结果写回业务系统

## 6. Agent 评测体系

| 评测维度 | 指标 |
| ---- | ---- |
| 任务质量 | Task Success Rate |
| 工具能力 | Tool Calling Accuracy |
| RAG 质量 | Recall、Precision、Faithfulness |
| 模型质量 | Accuracy、Hallucination Rate |
| 成本 | Token Cost、Cost per Task |
| 性能 | Latency、P95、P99 |
| 稳定性 | Failure Rate、Recovery Rate |
| 回归测试 | Golden Cases、Replay、Regression |

> 很多开发者容易忽略这一块，但企业会非常看重。

🎯 **最终目标：** 不仅能够开发 Agent，还能够通过数据证明 Agent 是否变得更好
