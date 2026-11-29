# LLM Systems Wiki

[简体中文](README.md) · **English**

[**Open the knowledge library →**](https://yanbozhang.github.io/llm-systems-wiki/)

**Learn LLM systems from equations to source code.**

LLM Systems Wiki is an open engineering knowledge library for developers and research learners. **Foundation knowledge** explains how models and systems work; **industry directions** show how those mechanisms combine in applications. Equations, teaching code, diagrams, and source evidence connect understanding with practice.

[![Knowledge checks](https://github.com/yanbozhang/llm-systems-wiki/actions/workflows/check.yml/badge.svg)](https://github.com/yanbozhang/llm-systems-wiki/actions/workflows/check.yml)
[![Stars](https://img.shields.io/github/stars/yanbozhang/llm-systems-wiki?style=social)](https://github.com/yanbozhang/llm-systems-wiki/stargazers)

[System overview](docs/大模型持续学习知识库.md) · [Repository guide](docs/仓库导览.md) · [Learning paths](wiki/paths/基础入门路径.md) · [Knowledge index](docs/知识点索引.md) · [Source library](sources/README.md)

## How the system is organized

**8 foundation modules · 53 topics · 159 knowledge units · 3 industry directions**

| Classification axis | Content hierarchy | Questions it answers |
|---|---|---|
| Foundation knowledge | Module → topic → knowledge unit | What is the mechanism, how is it implemented, and under which conditions does it hold? |
| Industry directions | Direction → scenarios and system architecture → progress and evidence | Which mechanisms fit the application, how do components cooperate, and how are results verified? |

The axes have many-to-many links through foundation topics. Industries are not additional foundation modules and do not add to topic or unit counts. Learning paths, capability maps, research reviews, and source records provide cross-cutting navigation and verification, not another module taxonomy.

## Foundations: from models to verifiable systems

| Module | Topics / units | Core question and scope |
|---|---:|---|
| [Architecture](wiki/modules/模型网络.md) | 4 / 12 | How tokens become output distributions: Transformers, attention heads, positions, FFNs, and normalization |
| [Training](wiki/modules/训练.md) | 7 / 21 | How capabilities are learned and adjusted: pretraining, SFT, preferences, rewards, RL, OPD/self-distillation, and experiment design |
| [Inference](wiki/modules/推理.md) | 4 / 12 | How models run efficiently: prefill/decode, KV caches, scheduling, and serving performance |
| [Agent Harness](wiki/modules/Harness.md) | 6 / 18 | How models operate in recoverable environments: state, context, memory, tools, and runtimes |
| [Knowledge & RAG](wiki/modules/知识库.md) | 5 / 15 | How answers remain traceable: retrieval, source versions, hybrid search, GraphRAG, and LLMwiki |
| [Applied Agents](wiki/modules/业务Agent.md) | 12 / 36 | How systems complete tasks: GUI, coding, terminal outcomes, failure attribution, and engineering cases |
| [Benchmark](wiki/modules/Benchmark.md) | 11 / 33 | How results can be compared: protocols, statistics, contamination, quality, performance, and safety |
| [Recursive Self-Improvement (RSI)](wiki/modules/RSI.md) | 4 / 12 | How experience becomes persistent improvement: candidates, independent validation, admission, rollback, and attribution |

Architecture, training, and inference establish model capabilities and execution. Harnesses, knowledge systems, and applied agents connect information, tools, and tasks. Benchmark provides evaluation methods across the system; RSI studies how improvements can be retained under validation constraints. **These are responsibilities, not eight mandatory sequential runtime stages.**

![Foundation knowledge map: modules, topics, and units](assets/知识地图预览.svg)

[Full knowledge map](assets/知识地图.svg) · [Capability map](docs/能力地图.md) · [Diagram index](docs/图示索引.md). Diagram labels are in Chinese.

## Industries: combining foundations around applications

| Direction | Typical scenarios | System concerns |
|---|---|---|
| [Autonomous driving](industries/autonomous-driving/README.md) | Driver assistance and autonomous driving under defined operating conditions | Perception, prediction, planning, control, vehicle/cloud responsibilities, and closed-loop validation |
| [Embodied intelligence](industries/embodied-intelligence/README.md) | Manipulation, mobile operation, and whole-body coordination | Instructions, perception, memory, actions, control, and task generalization |
| [Image & video generation](industries/image-video-generation/README.md) | Text-to-image, text-to-video, editing, and content production | Conditioning, generative backbones, sampling, multi-shot generation, post-training, and deployment evaluation |

Industry articles follow scenario questions, system decomposition, progress evidence, limitations, and foundation study links. Research claims, vendor reports, and actual reproductions are distinguished. Directions may share mechanisms without sharing interchangeable task metrics.

[Industry overview and relationship map](industries/README.md) · [Module research reviews](wiki/frontiers/README.md)

## Choose a learning entry

| Your goal | Recommended entry |
|---|---|
| Build an overall understanding | [System overview](docs/大模型持续学习知识库.md) → [Prerequisites](docs/共同基础.md) → [Foundations path](wiki/paths/基础入门路径.md) |
| Understand a specific mechanism | [Knowledge index](docs/知识点索引.md) → topic explanation → [Teaching code](examples/README.md) |
| Study post-training | [Post-training guide](docs/后训练学习路线.md): SFT, preferences, rewards, RL, OPD, and independent evaluation |
| Understand agent engineering | [Agent development path](wiki/paths/Agent开发路径.md) · [Agent framework guide](docs/Agent开源方案导读.md) |
| Trace an application back to principles | [Industry directions](industries/README.md) → linked foundation topics → sources and evaluation conditions |
| Demonstrate understanding | [Capability map](docs/能力地图.md) → [Capstone projects](docs/跨模块实践项目.md) → [Experiment record](templates/实验记录模板.md) |
| Check research and implementation evidence | [Research reviews](wiki/frontiers/README.md) · [Source library](sources/README.md) · [Learning resources](docs/系统学习资源指南.md) |

Six paths cover [foundations](wiki/paths/基础入门路径.md), [systems engineering](wiki/paths/系统工程路径.md), [agent development](wiki/paths/Agent开发路径.md), [evaluation](wiki/paths/Benchmark学习路径.md), [GUI agents](wiki/paths/GUI智能体实践路径.md), and [coding agents](wiki/paths/AI编程智能体实践路径.md). Paths define reading order; capability goals define deliverables and acceptance criteria for understanding, derivation, practice, and evaluation.

## From reading to practice

1. Read the module architecture and topic overview; identify the question, inputs, outputs, and prerequisites.
2. Derive the unit's equations, run its teaching function, and explain the computation or state transition using its diagram.
3. Inspect the source's reading scope and pinned implementation; record what the teaching model leaves out.
4. Change an assumption, construct a counterexample or small experiment, and explain the limits of the result.

Examples use only the **Python 3.11+ standard library**. No API key, GPU, or network access is needed:

```bash
git clone https://github.com/yanbozhang/llm-systems-wiki.git
cd llm-systems-wiki
python examples/inference/kv-cache.py
python examples/harness/langgraph.py
```

Teaching calculations and unit tests verify small mathematical and state properties. They do not constitute model training, end-to-end framework evaluation, or vehicle/robot reproduction. Real experiments require their own environment, data, version, and execution records; finishing a reading does not establish mastery.

## Content, website, and evidence boundaries

Markdown holds the articles. Structured registries manage modules, topics, units, and relationships. The Astro website reads the same content directly: the repository and website are two interfaces to one knowledge system, not separate copies.

The website supports search, module filters, learning paths, equations, code, diagram controls, local bookmarks, themes, and Chinese/English navigation. **Knowledge articles are primarily in Chinese; the English introduction and interface do not imply a full translation.** See the [repository guide](docs/仓库导览.md) for directory responsibilities and [website development](web/README.md) for local setup.

Source cards retain original URLs, versions, actual reading scope, and archive status. Downloading is not full-text reading, and an author's report is not independent validation. Candidate sources require reading and editorial review before becoming published knowledge; collection does not automatically overwrite conclusions.

## Contributing and license

Contributions can be equation corrections, source walkthroughs, counterexamples, or reproducible experiments. The [contribution guide](CONTRIBUTING.md) covers content contracts, checks, and submissions; the [guide index](docs/README.md) separates reader resources from maintenance procedures.

Original writing and teaching code use the [MIT License](LICENSE). Papers, courses, trademarks, and third-party code retain their own rights and licenses. Links, quotations, and short excerpts do not relicense third-party material.
