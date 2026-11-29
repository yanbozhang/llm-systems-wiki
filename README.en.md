# LLM Systems Wiki

[简体中文](README.md) · **English**

[**Open the knowledge library →**](https://yanbozhang.github.io/llm-systems-wiki/)

**Learn LLM systems from equations to source code.**

An open engineering field guide that connects research papers, official documentation, and pinned source code with derivations, runnable teaching examples, and implementation diagrams. Explore Transformer architecture, training, inference, RAG, agent harnesses, applied agents, and evaluation.

[![Knowledge checks](https://github.com/yanbozhang/llm-systems-wiki/actions/workflows/check.yml/badge.svg)](https://github.com/yanbozhang/llm-systems-wiki/actions/workflows/check.yml)
[![Release](https://img.shields.io/github/v/release/yanbozhang/llm-systems-wiki)](https://github.com/yanbozhang/llm-systems-wiki/releases)
[![Stars](https://img.shields.io/github/stars/yanbozhang/llm-systems-wiki?style=social)](https://github.com/yanbozhang/llm-systems-wiki/stargazers)

**8 areas · 53 topics · 159 knowledge units · 53 Python examples · 6 learning paths.** Modules start with system architecture and explanation; topics start with an overview before equations, code, diagrams and boundaries. Historical v1.0 release manifests remain unchanged.

New: [Post-training guide: SFT, reinforcement learning and OPD](docs/后训练学习路线.md) · [Research and version notes](wiki/frontiers/训练研究进展.md). The guide content is in Chinese.

**A separate industry axis:** [Autonomous driving](industries/autonomous-driving/README.md) · [Embodied intelligence](industries/embodied-intelligence/README.md) · [Image & video generation](industries/image-video-generation/README.md) · [Industry progress](industries/README.md). These three application directions link to the eight foundation modules without inflating foundation or knowledge-unit counts. Articles remain in Chinese.

[![Industry directions: driving, embodied intelligence, and image/video generation](assets/industry-preview.png)](industries/README.md)

The update adds [Recursive Self-Improvement (RSI)](wiki/modules/RSI.md), organizes [Harness](wiki/modules/Harness.md) around eight responsibilities, and separates [GraphRAG](wiki/topics/GraphRAG与LLMWiki.md) from [LLMwiki](wiki/topics/LLMwiki知识编纂与更新.md).

The website supports search, module filters, learning paths, article navigation, code highlighting, mathematical notation, diagrams, saved articles, light/dark themes, and Chinese/English navigation. **The knowledge articles are currently written in Chinese.** This English README and the translated interface do not imply that the full library has been translated.

[Browse the library](https://yanbozhang.github.io/llm-systems-wiki/library/) · [Learning paths](https://yanbozhang.github.io/llm-systems-wiki/paths/) · [Capability map](docs/能力地图.md) · [Agent framework guide](docs/Agent开源方案导读.md) · [Changelog](CHANGELOG.md)

[Full knowledge diagram](assets/知识地图.svg) · [Full capability diagram](assets/能力地图.svg) · [Editable diagram sources](docs/图示索引.md). Diagram labels remain in Chinese.

The [compact knowledge map](assets/知识地图预览.svg) includes every topic, including SFT, reinforcement learning, OPD/self-distillation, rewards, and post-training experiment design.

[![Knowledge library website preview](assets/site-preview.png)](https://yanbozhang.github.io/llm-systems-wiki/)

## Choose a starting point

| Your goal | Start here |
|---|---|
| Learn the foundations and run small examples | [Repository guide](docs/仓库导览.md) · [Foundations path](wiki/paths/基础入门路径.md) |
| Follow research and engineering changes in 2026 | [Research across seven areas](wiki/frontiers/README.md) · [Reading site](https://yanbozhang.github.io/llm-systems-wiki/research/) |
| Trace a paper, source version, or local archive | [Source library](sources/README.md) · [Complete index](sources/来源索引.md) |

The new reading collection connects 14 ICML/ACL 2026 papers and 14 open-source projects to the existing foundations. Each entry distinguishes conference records, full-text reading, abstract-only evidence, releases, and current commits. Every source has its own directory. Local copies of third-party material are kept outside version control unless redistribution rights have been reviewed. Research articles are written in Chinese.

## Start with a question

| What would you like to understand? | Read | Teaching example |
|---|---|---|
| Why is attention scaled by the square root of the head dimension? | [Transformer and autoregressive generation](wiki/topics/Transformer与自回归生成.md) | [transformer.py](examples/network/transformer.py) |
| How does GQA change the KV cache budget? | [MHA, MQA, and GQA](wiki/topics/MHA与MQA及GQA.md) · [KV cache](wiki/topics/KV缓存原理与显存估算.md) | [kv-cache.py](examples/inference/kv-cache.py) |
| What do LoRA and DPO optimize? | [SFT and LoRA](wiki/topics/监督微调与LoRA.md) · [DPO](wiki/topics/偏好学习与DPO.md) | [preference.py](examples/training/preference.py) |
| Why can a RAG system retrieve evidence and still answer incorrectly? | [RAG and cited answers](wiki/topics/RAG与引用回答.md) · [RAG evaluation](wiki/topics/RAG检索与回答评测.md) | [rag.py](examples/knowledge/rag.py) |
| How does a Codex CLI tool call reach execution? | [Codex CLI architecture](wiki/topics/CodexCLI架构与执行.md) | [codex-cli.py](examples/agents/codex-cli.py) |
| What are Claude Code's public workflow and extension boundaries? | [Claude Code workflow and extensions](wiki/topics/ClaudeCode工作流与扩展边界.md) | [claude-code.py](examples/agents/claude-code.py) |
| How does a mobile agent move from a screenshot to task completion? | [Mobile-Agent](wiki/topics/MobileAgent多智能体协作.md) · [AppAgent](wiki/topics/AppAgent探索与技能学习.md) · [UI-TARS](wiki/topics/UITARS感知与动作执行.md) | [mobile-agent.py](examples/agents/mobile-agent.py) |
| Why do agents need checkpoints as well as conversation history? | [LangGraph](wiki/topics/LangGraph状态图与持久化.md) · [AutoGen](wiki/topics/AutoGen对话团队与终止.md) | [langgraph.py](examples/harness/langgraph.py) |
| How do coding agents read, edit, and verify a repository? | [OpenHands](wiki/topics/OpenHands事件流与运行时.md) · [SWE-agent](wiki/topics/SWEAgent与智能体计算机接口.md) · [Aider](wiki/topics/Aider仓库地图与编辑协议.md) | [aider.py](examples/agents/aider.py) |
| Are two leaderboard scores actually comparable? | [Evaluation protocols](wiki/topics/评测协议与可复现性.md) · [Metrics and statistics](wiki/topics/评测指标与统计推断.md) | [benchmark-metrics.py](examples/benchmark/benchmark-metrics.py) |

## The knowledge stack

| Area | Topics / units | Coverage |
|---|---:|---|
| [Architecture](wiki/modules/模型网络.md) | 4 / 12 | Transformers, attention heads, RoPE, feed-forward networks, normalization |
| [Training](wiki/modules/训练.md) | 7 / 21 | SFT, preferences and rewards, RL, on-policy/self-distillation, experiment design, pretraining foundations |
| [Inference](wiki/modules/推理.md) | 4 / 12 | Prefill/decode, KV cache, paging, scheduling, performance |
| [Agent harnesses](wiki/modules/Harness.md) | 6 / 18 | State, context, memory, tools, LangGraph, AutoGen |
| [Knowledge and RAG](wiki/modules/知识库.md) | 5 / 15 | Retrieval, source versions, hybrid search, separate GraphRAG and LLMwiki topics |
| [Applied agents](wiki/modules/业务Agent.md) | 12 / 36 | Task completion, GUI, coding, failure analysis, eight implementation case studies |
| [Evaluation](wiki/modules/Benchmark.md) | 11 / 33 | Protocols, statistics, contamination, model/agent/RAG/multimodal tasks, judges, systems, safety |
| [Recursive Self-Improvement (RSI)](wiki/modules/RSI.md) | 4 / 12 | 递归自我改进: improvement loops, memory and skills, system and improver evolution, evaluation and attribution |

Choose a path: [foundations](wiki/paths/基础入门路径.md), [systems engineering](wiki/paths/系统工程路径.md), [agent development](wiki/paths/Agent开发路径.md), [evaluation](wiki/paths/Benchmark学习路径.md), [GUI agents](wiki/paths/GUI智能体实践路径.md), or [coding agents](wiki/paths/AI编程智能体实践路径.md). The [resource guide](docs/系统学习资源指南.md) connects courses, papers, source code, and exercises.

## Use the library

1. Choose a knowledge unit and work through its assumptions, symbols, and small numerical or state example.
2. Run the teaching function, change one condition, and explain the resulting behavior.
3. Follow the pinned source links and identify what the teaching model leaves out.
4. Keep a [learning record](templates/学习记录模板.md), document experiments, or contribute a correction.

The examples use **Python 3.11+ and its standard library**. They do not require an API key, GPU, or network access.

```bash
git clone https://github.com/yanbozhang/llm-systems-wiki.git
cd llm-systems-wiki
python examples/inference/kv-cache.py
python examples/harness/langgraph.py
```

Teaching tests verify small-scale mathematical properties, state invariants, and documented boundaries. They do not establish full model benchmark results, real-device task success, or end-to-end framework reproduction. Claude Code coverage is limited to public product behavior and SDK interfaces; Codex CLI coverage is based on pinned public source code.

## Contribute

A corrected derivation, a source-code walkthrough, a useful counterexample, or a reproducible experiment can improve this library. See [CONTRIBUTING.md](CONTRIBUTING.md) for content contracts, development commands, checks, and pull request expectations.

Use the [knowledge issue template](https://github.com/yanbozhang/llm-systems-wiki/issues/new?template=knowledge.yml) to suggest an improvement. If an article helps, **star the repository** or share its direct link so another reader can follow the code and evidence.

## Website development

The Astro frontend lives in `web/` and reads the repository's Markdown and knowledge manifests directly. It does not maintain a separate copy of the articles. See the [website development notes](web/README.md) for setup, type checking, builds, and tests. GitHub Pages hosts the public reading site.

## Sources and license

The [source index](sources/来源索引.md) and [knowledge-unit manifest](knowledge/units.json) connect explanations to specific papers, documents, and source versions. Original repository content and teaching code use the [MIT License](LICENSE). Referenced papers, courses, trademarks, and third-party code retain their respective rights and licenses.
