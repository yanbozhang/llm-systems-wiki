# LLM Systems Wiki

**简体中文** · [English](README.en.md)

[**打开知识库网站 →**](https://yanbozhang.github.io/llm-systems-wiki/)

**从公式到源码，系统学习大模型与 Agent。**

LLM Systems Wiki 是面向开发者与研究学习者的开放工程知识库。它以**底层知识**解释模型和系统如何工作，以**行业方向**说明这些机制如何组合成应用，并用公式、教学代码、结构图和来源证据连接理解与实践。

[![知识库检查](https://github.com/yanbozhang/llm-systems-wiki/actions/workflows/check.yml/badge.svg)](https://github.com/yanbozhang/llm-systems-wiki/actions/workflows/check.yml)
[![Stars](https://img.shields.io/github/stars/yanbozhang/llm-systems-wiki?style=social)](https://github.com/yanbozhang/llm-systems-wiki/stargazers)

[系统介绍](docs/大模型持续学习知识库.md) · [仓库导览](docs/仓库导览.md) · [学习路径](wiki/paths/基础入门路径.md) · [全部知识点](docs/知识点索引.md) · [来源资料库](sources/README.md)

## 系统如何组织

**8 个底层模块 · 53 个主题 · 159 个知识点 · 3 个行业方向**

| 分类轴 | 内容层级 | 回答的问题 |
|---|---|---|
| 底层知识 | 模块 → 主题 → 知识点 | 原理是什么，如何实现，什么条件下成立？ |
| 行业方向 | 方向 → 场景与系统架构 → 进展与证据 | 哪些机制适合这个场景，系统如何协作，效果如何验证？ |

两条分类轴通过基础主题建立多对多关联。行业不是第九个底层模块，也不重复计算主题或知识点。学习路径、能力地图、研究进展与来源资料库是跨内容的阅读和验证入口，不是另一套模块分类。

## 底层知识：从模型到可验证系统

| 模块 | 主题 / 知识点 | 核心问题与范围 |
|---|---:|---|
| [模型网络](wiki/modules/模型网络.md) | 4 / 12 | token 怎样变成输出分布：Transformer、注意力头、位置编码、FFN 与归一化 |
| [训练](wiki/modules/训练.md) | 7 / 21 | 能力怎样形成与调整：预训练、SFT、偏好与奖励、强化学习、OPD/自蒸馏与实验设计 |
| [推理](wiki/modules/推理.md) | 4 / 12 | 模型怎样高效运行：Prefill/Decode、KV 缓存、调度与服务性能 |
| [Harness](wiki/modules/Harness.md) | 6 / 18 | 模型怎样进入可恢复的执行环境：状态、上下文、记忆、工具与运行时 |
| [知识库](wiki/modules/知识库.md) | 5 / 15 | 回答怎样有据可查：RAG、来源版本、混合检索、GraphRAG 与 LLMwiki |
| [业务 Agent](wiki/modules/业务Agent.md) | 12 / 36 | 系统怎样完成任务：GUI、AI 编程、任务终态、失败归因与工程案例 |
| [Benchmark](wiki/modules/Benchmark.md) | 11 / 33 | 结果怎样可信比较：协议、统计、污染、质量、性能与安全评测 |
| [递归自我改进（RSI）](wiki/modules/RSI.md) | 4 / 12 | 经验怎样成为持久改进：候选更新、独立验证、版本准入、回退与收益归因 |

模型网络、训练和推理构成模型能力与运行基础；Harness、知识库和业务 Agent 连接外部信息、工具与任务；Benchmark 为各部分提供评价方法，RSI 研究如何在验证约束下保留改进。**这是一种职责关系，不是要求所有系统都按八个模块串行执行。**

![底层知识地图：模块、主题与知识点](assets/知识地图预览.svg)

[完整知识地图](assets/知识地图.svg) · [能力地图](docs/能力地图.md) · [图示索引](docs/图示索引.md)

## 行业方向：按场景组合底层知识

| 方向 | 典型场景 | 系统关注点 |
|---|---|---|
| [自动驾驶](industries/autonomous-driving/README.md) | 道路车辆的驾驶辅助与限定条件无人驾驶 | 感知、预测、规划、控制、车云分工与闭环验证 |
| [具身智能](industries/embodied-intelligence/README.md) | 机械臂、移动操作与全身协同 | 指令、感知、记忆、动作、控制与任务泛化 |
| [图片/视频生成](industries/image-video-generation/README.md) | 文生图、文生视频、编辑与内容生产 | 条件编码、生成骨干、采样、多镜头、后训练与部署评测 |

行业文章按“场景问题 → 系统拆解 → 进展证据 → 条件与误区 → 基础学习”组织。研究主张、厂商报告和真实复现分别标注；不同方向可以共享模型、训练和评测知识，但不能直接混用任务指标。

[行业总览与关系地图](industries/README.md) · [模块研究进展](wiki/frontiers/README.md)

## 如何开始学习

| 你的目标 | 推荐入口 |
|---|---|
| 建立整体认知 | [系统介绍](docs/大模型持续学习知识库.md) → [共同基础](docs/共同基础.md) → [基础入门路径](wiki/paths/基础入门路径.md) |
| 理解一个具体机制 | [知识点索引](docs/知识点索引.md) → 主题解释 → [教学代码](examples/README.md) |
| 系统学习后训练 | [后训练学习路线](docs/后训练学习路线.md)：SFT、偏好、奖励、RL、OPD 与独立验收 |
| 理解 Agent 工程 | [Agent 开发路径](wiki/paths/Agent开发路径.md) · [Agent 方案导读](docs/Agent开源方案导读.md) |
| 从应用场景反查原理 | [行业方向](industries/README.md) → 关联基础主题 → 来源与评测条件 |
| 检验自己是否掌握 | [能力地图](docs/能力地图.md) → [跨模块实践](docs/跨模块实践项目.md) → [实验记录](templates/实验记录模板.md) |
| 核对论文与实现依据 | [研究进展](wiki/frontiers/README.md) · [来源资料库](sources/README.md) · [系统学习资源](docs/系统学习资源指南.md) |

六条学习路径分别面向[基础入门](wiki/paths/基础入门路径.md)、[系统工程](wiki/paths/系统工程路径.md)、[Agent 开发](wiki/paths/Agent开发路径.md)、[Benchmark](wiki/paths/Benchmark学习路径.md)、[GUI 智能体](wiki/paths/GUI智能体实践路径.md)和[AI 编程智能体](wiki/paths/AI编程智能体实践路径.md)。路径选择阅读顺序，能力地图定义“理解、推导、实践、评估”的产物与验收标准。

## 从阅读到实践

1. 先看模块架构和主题总览，确认问题、输入输出与前置条件。
2. 沿知识点推导公式，运行教学函数，对照结构图解释计算或状态变化。
3. 查阅来源的读取范围与固定版本实现，记录教学模型省略的工程条件。
4. 改变一个假设，构造反例或最小实验，用结果说明理解的边界。

教学示例仅依赖 **Python 3.11+ 标准库**，不需要 API Key、GPU 或联网：

```bash
git clone https://github.com/yanbozhang/llm-systems-wiki.git
cd llm-systems-wiki
python examples/inference/kv-cache.py
python examples/harness/langgraph.py
```

教学计算和单元测试验证小规模数学与状态性质，不代表完成模型训练、框架端到端实验、车辆或机器人复现。真实实验必须另有环境、数据、版本和运行记录；阅读完成也不等于能力掌握。

## 内容、网站与可信边界

Markdown 保存知识正文，结构化清单管理模块、主题、知识点及其关联，Astro 网站直接读取这些内容。仓库和网站是同一知识系统的两种阅读方式，不维护两套正文。

网站支持搜索、模块筛选、学习路径、公式、代码、图示缩放、本地收藏、明暗主题和中英文导航。**知识正文以中文为主；英文介绍与界面不代表全文已翻译。** 目录职责见[仓库导览](docs/仓库导览.md)，本地开发见[网站开发](web/README.md)。

来源资料卡保留原文链接、版本、实际读取范围与保存状态。取得文件不等于读过全文，作者报告不等于独立验证。来源候选必须经过阅读与编纂审查才能进入正式内容，不自动覆盖已发布结论。

## 贡献与许可

欢迎贡献公式更正、源码导读、反例和可复查实验。[贡献指南](CONTRIBUTING.md)说明内容契约、检查命令与提交要求；[学习与维护指南](docs/README.md)区分读者入口和维护流程。

仓库原创内容与教学代码采用 [MIT License](LICENSE)。论文、课程、商标与第三方代码保留原有权利和许可；引用、链接或短摘不改变第三方材料的许可。
