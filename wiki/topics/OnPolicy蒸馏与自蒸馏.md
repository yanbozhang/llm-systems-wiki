---
id: on-policy-distillation
module: training
status: published
page_version: 1
last_checked: 2026-11-28
depth: worked
practice_status: designed
claim_ids: [claim-opd-prefix-v1, claim-opd-divergence-v1, claim-opd-support-v1]
---
# On-Policy蒸馏与自蒸馏

**一句话：让学生先自己作答，再让教师在学生实际走到的位置上指导它。** 重点不是“把教师答案抄一遍”，而是“学生走错以后，教师仍能告诉它下一步的分布应怎样改”。

想象老师教解题：SFT 是学习示范解答，终局奖励 RL 是做完后评分，OPD 则允许学生自己写步骤，老师在这些步骤对应的上下文中给出更细的指导。这个比喻只对应典型设置；RL 也能使用过程奖励或文本反馈，OPD 的教师也可能不可靠。

| 先问什么 | 再决定什么 |
| --- | --- |
| 前缀是示范写的，还是当前学生写的？ | off-policy 与 on-policy 的数据分布 |
| 教师给完整概率、top-k 还是已采样 token 的分数？ | 监督的信息量、成本和估计器 |
| 优化 forward KL、reverse KL，还是广义 JSD？ | 分布匹配的目标，不由 OPD 名字自动决定 |
| 教师是外部专家、同模型加反馈，还是多个专家？ | 普通蒸馏、自蒸馏与多教师路由 |

入门先读知识点一，已有交叉熵基础再读知识点二，接入框架前必须读知识点三。[后训练学习路线](../../docs/后训练学习路线.md)给出它与 SFT、DPO、RLVR 的关系。

## 学习目标

- 用“前缀分布”和“反馈形式”两条轴区分 SFT、序列蒸馏、OPD、SDPO、SDFT。
- 手算两个 KL 的数值与学生 logits 梯度，识别固定采样前缀的梯度边界。
- 用一个反例说明 top-k 重归一化为什么可能掩盖大部分教师—学生差异。

## 前置知识

需要条件概率、下一 token 交叉熵和 softmax；建议先读[监督微调](监督微调与LoRA.md)。只理解 OPD 不需要先掌握全部 PPO 细节；实现异步或采样 token 版本时，再读[后训练系统与实验设计](后训练系统与实验设计.md)。

本页 $p$ 表示学生分布， $q$ 表示教师分布， $s=(x,y_{\lt t})$ 表示提示与已经生成的前缀。教师可以比学生大，也可以与学生相同但看到额外信息。所有教学例子是小词表、固定输入的精确计算，**没有执行大模型训练**。

## 基本机制

### 不要把四种蒸馏混为一谈

| 方法 | 谁生成训练前缀 | 监督对象 | 关键限制 |
| --- | --- | --- | --- |
| Sequence KD | 教师生成完整答案，离线保存 | 把答案当标签做 SFT | 学生错误前缀可能没出现在训练中 |
| 离线 logits KD | 固定数据或教师轨迹 | 教师在这些前缀上的概率 | 稠密监督不等于 on-policy |
| On-Policy Distillation | 当前学生或受控近旧策略 | 教师在学生前缀上的分布/分数 | 必须核对真正的采样来源、teacher 可用性和成本 |
| On-policy 自蒸馏 | 学生自己生成 | 同模型在额外信息条件下的分布 | 额外信息必须有来源；teacher 分支停止梯度 |

GKD 的论文已在 2023 年提出学生生成数据与可选分布距离；因此不能把 OPD 说成 2026 年刚出现的新算法。2026 年的新进展主要包括反馈条件自蒸馏、多教师能力整合、长时程 Agent 和异步实现。[GKD 方法§3](https://arxiv.org/html/2306.13649v3)

### 一次 OPD 更新

1. 固定本轮学生采样版本、教师版本、tokenizer、模板与解码参数。
2. 学生根据提示生成回复，保存 token、mask 和必要的行为 log 概率。
3. 教师读取**同一条学生前缀**，计算相应下一 token 的分布或分数，而不是改成一条教师自己的完整解答。
4. 在有效学生输出位置计算蒸馏损失；prompt、padding、工具返回按协议屏蔽。
5. 更新学生，重新采样；异步数据还需版本滞后与概率比检查。
6. 在未参与教师构造和选点的测试集上检验真实质量、旧能力与推理成本。

教师能高质量续写自己的历史，不意味着它也能可靠指导任意学生错误历史。先测“教师在学生访问状态上的质量”，再考虑增加 rollout。

## 推导或示例

以下片段调用[完整标准库实现](../../examples/training/distillation.py)中的同名函数。直接运行 `python examples/training/distillation.py` 可得到全部数值；函数是独立教学计算，不依赖 TRL。

### 知识点一：前缀分布决定学生在哪里得到指导

**先看一个盲区。** 只有两类前缀：“正常路径”和“已经犯错”。教师示范全部落在正常路径，而学生有 40% 的概率走到错误前缀。即使正常路径已经学得很好，离线训练仍可能完全没有指导错误前缀。

把某种前缀采样分布记为 $\mu(s)$ ，局部蒸馏目标写成：

$$
L_\mu(\theta)=\sum_s\mu(s)\,D\!\left(q(\cdot\mid s),p_\theta(\cdot\mid s)\right).
$$

$D$ 是已明确方向的分布距离； $\mu$ 不由 $D$ 决定。示范前缀可取 $\mu_{\mathrm{demo}}=(1,0)$ ，学生前缀可取 $\mu_{\mathrm{student}}=(0.6,0.4)$ 。这里用给定的有限分布做精确求和，不假装已经运行了采样器。

```python
from math import log

student = [[log(0.8), log(0.2)], [log(0.8), log(0.2)]]
teacher = [[log(0.8), log(0.2)], [log(0.2), log(0.8)]]
offline = prefix_objective([1.0, 0.0], student, teacher)
on_policy = prefix_objective([0.6, 0.4], student, teacher)
```

正常前缀的两个分布完全相同，KL 为 0。错误前缀的 forward KL 是 $0.6\log4\approx0.8318$ 。于是离线加权损失为 0，学生前缀加权损失约为 0.3327；错误前缀第一项 logit 的加权梯度从 0 变为 0.24。这里揭示的是**训练信号是否覆盖某状态**，不是证明某算法已经改善真实任务成绩。

```mermaid
flowchart TD
    Prompt["同一批提示"] --> Demo["示范前缀分布：正常路径"]
    Prompt --> Student["学生前缀分布<br/>正常与错误路径"]
    Demo --> TeacherA["教师在示范前缀上评分"]
    Student --> TeacherB["教师在学生前缀上评分"]
    TeacherA --> Offline["错误前缀可能没有更新"]
    TeacherB --> Online["错误前缀也能得到局部指导"]
```

**梯度边界。** GKD 的常见实现先采样，再将这些前缀视作固定数据优化局部损失；不对前缀采样过程反向传播。本例同样固定 $\mu$ 。这不是“对整个轨迹期望求全导数”的实现；不要无说明地把两者当作同一个梯度。[GKD Eq.4–5 与 Algorithm 1](https://arxiv.org/html/2306.13649v3) · [作者的 OPD 解释](https://thinkingmachines.ai/blog/on-policy-distillation/)

**Agent 的额外一层。** 从旧的环境历史中抽一个 prefix，再让当前学生生成一个新回复，是“回复 on-policy、历史 off-policy”。CARE-OPD 正是围绕历史覆盖、教师可靠性和回放位置选择做设计，不应因为回复是新生成的就称整条轨迹完全 on-policy。[CARE-OPD §3.1–3.4](https://arxiv.org/html/2611.34756v1)

### 知识点二：KL方向、教师停止梯度与采样估计

对固定前缀、共同词表，令 $p=\mathrm{softmax}(z/T)$ 、 $q=\mathrm{softmax}(z_T/T)$ 。 $z$ 是学生 logits， $T\gt0$ 是温度；本节教师分布固定，不更新教师参数。

$$
D_{\mathrm{forward}}=D_{\mathrm{KL}}(q\Vert p)=\sum_vq_v\log\frac{q_v}{p_v},
\qquad
D_{\mathrm{reverse}}=D_{\mathrm{KL}}(p\Vert q)=\sum_vp_v\log\frac{p_v}{q_v}.
$$

在不额外乘 $T^2$ 的约定下，两个局部梯度是：

$$
\frac{\partial D_{\mathrm{forward}}}{\partial z_v}=\frac{p_v-q_v}{T},
\qquad
\frac{\partial D_{\mathrm{reverse}}}{\partial z_v}
=\frac{p_v}{T}\left(\log\frac{p_v}{q_v}-D_{\mathrm{reverse}}\right).
$$

**直觉。** Forward KL 对教师认为有概率的地方施加覆盖压力；reverse KL 会强烈抑制学生放在教师低概率位置的质量。常说的“mode covering / mode seeking”是受模型表达能力、支持集和优化影响的直觉，不是无条件定理或算法排名。

```python
from math import log

student_logits = [log(0.8), log(0.2)]
teacher_logits = [log(0.2), log(0.8)]
forward = distillation_terms(student_logits, teacher_logits, "forward")
reverse = distillation_terms(student_logits, teacher_logits, "reverse")
```

这组对称分布让两个 KL 数值恰巧相同，约为 0.8318，但第一项梯度不同：forward 为 0.6，reverse 约为 0.4436。**损失数值相同不代表训练更新相同。** 测试通过有限差分核对两种梯度和三个温度，不能据此宣称已验证真实模型收敛。

```mermaid
flowchart LR
    Prefix["固定同一学生前缀"] --> Student["学生 logits：可求梯度"]
    Prefix --> Teacher["教师 logits：停止梯度"]
    Student --> Loss["明确 KL 方向与温度"]
    Teacher --> Loss
    Loss --> Gradient["只更新学生参数"]
```

**采样 token 不等于完整词表。** 在固定前缀上，若动作确由 $p$ 采样，reverse KL 的局部 score-function 估计可写成：

$$
g(a)=\mathrm{stopgrad}\!\left(\log p(a)-\log q(a)\right)\nabla_\theta\log p_\theta(a),
\qquad a\sim p.
$$

它利用 $\mathbb E_p[\nabla\log p]=0$ ，不是把固定样本的 `logp_student - logp_teacher` 当普通损失直接反传。若数据来自行为策略 $\mu\ne p$ ，还涉及重要性加权、共同支持和裁剪偏差；完整轨迹还涉及历史分布，不由这一个局部式子自动解决。[TRL SDPO 损失函数](https://github.com/huggingface/trl/blob/39c749ed9ce139c594b4e8540fecd0b3cbcf19c9/trl/experimental/sdpo/loss_utils.py)

**自蒸馏不是无源提升。** SDPO 的教师可看到运行反馈或同组成功解答，学生不看；SDFT 利用示范条件下的模型作教师。两者都依赖额外信息与模型的上下文利用能力。SDFT v2 理论部分讨论 reverse KL，但实践部分报告 forward KL 更好；SDPO 又有多种估计模式。必须注明具体版本，不能混称“自蒸馏统一用 reverse KL”。[SDFT v2 §3](https://arxiv.org/html/2601.19897v2) · [SDPO v2 §2](https://arxiv.org/html/2601.20802v2)

### 知识点三：top-k、词表和监督mask改变了什么

全词表教师分布开销大，top-k 可以降低传输和损失计算成本。但它引入了一个重要选择：扔掉尾部再重归一化，还是保留一个“其他 token”的质量桶？

给定共同索引集合 $K$ ，保留质量为 $m_p=\sum_{v\in K}p_v$ 、 $m_q=\sum_{v\in K}q_v$ 。条件分布和带尾部桶的分布分别为：

$$
\widehat p_v=\frac{p_v}{m_p},\quad \widehat q_v=\frac{q_v}{m_q},
\qquad
\overline p=(\{p_v\}_{v\in K},1-m_p),\quad
\overline q=(\{q_v\}_{v\in K},1-m_q).
$$

取学生 $(0.1,0.45,0.45)$ 、教师 $(0.9,0.05,0.05)$ ，只保留第一个 token。二者在这个 top-1 条件分布上都是 $(1)$ ，KL=0；但保留质量分别为0.1和0.9，差异显然没有消失。

```python
student_probs = [0.1, 0.45, 0.45]
teacher_probs = [0.9, 0.05, 0.05]
conditional = topk_distillation(student_probs, teacher_probs, [0], include_tail=False)
with_tail = topk_distillation(student_probs, teacher_probs, [0], include_tail=True)
```

带尾部桶的 reverse KL 为 $0.8\log9\approx1.7578$ 。它保留尾部总质量，但仍丢失尾部内部差异；共同分桶后的 KL 不超过完整 KL，不能一概称为与全词表完全等价。

```mermaid
flowchart TD
    Aligned["确认同一前缀与词表<br/>核对 token ID"] --> TopK["选择共同 top-k 索引"]
    TopK --> Conditional["丢弃尾部：比较条件分布"]
    TopK --> Tail["保留其他桶<br/>比较粗粒度分布"]
    Conditional --> Report["报告捕获概率质量<br/>及有效 mask"]
    Tail --> Report
```

固定版本 TRL 的 SDPO 本地 top-k 实现在学生支持上取教师分数；服务端版本可能返回教师自己的 top-k，不能未经核对互换。普通 logits 对齐至少需要相同 token 语义；词表大小相等只是必要的形状检查之一。异 tokenizer 蒸馏需要额外的序列或分布对齐方法，不在此教学实现范围内。[SDPO 源码](https://github.com/huggingface/trl/blob/39c749ed9ce139c594b4e8540fecd0b3cbcf19c9/trl/experimental/sdpo/loss_utils.py) · [DistillationTrainer 的约束](https://github.com/huggingface/trl/blob/39c749ed9ce139c594b4e8540fecd0b3cbcf19c9/docs/source/distillation_trainer.md)

## 适用条件与限制

| 场景 | 可以考虑 | 先排除的误解 |
| --- | --- | --- |
| 学生比示范更容易走入错误状态 | 学生 rollout + 教师局部指导 | “教师能力强”不代表它能可靠评估任意错误前缀 |
| 没有外部大教师，但有可靠反馈/示范 | SDPO / SDFT 等自教师方法 | 没有额外有效信息时，不存在免费新知识 |
| 多个领域各有专家 | 按任务路由的多教师 OPD | MOPD 不是默认平均教师 logits，也不是权重合并 |
| 长时程 Agent 交互很贵 | 有明确覆盖审计的 prefix replay | 回放不是完全新鲜的环境轨迹，收集和筛选成本也要计入 |
| 需要不同推理预算 | 分档教师或 RL 与稠密锚的组合 | 单轮分档成功不能保证迁移到多轮 Agent |

截至2026-11-28，TRL v1.19.0 提供正式的 `DistillationTrainer`；旧 GKD 和 SDPO 等入口仍有实验性命名空间。本文基于固定 release 代码阅读，不把接口示例称为已运行训练。[版本与研究综述](../frontiers/训练研究进展.md)

“OPD 不遗忘”“OPD 一定比 RL 便宜”都过强。新任务增益、旧能力保留、教师质量、采样/教师前向成本及评测分布都要分别检查。11月的保留能力研究明确挑战了未经同等调参的 SFT/SDFT 比较。[SFT 保留能力研究](https://arxiv.org/html/2611.34579v1)

## 实践任务

1. **入门：前缀覆盖表。** 运行 `distillation.py`，把错误前缀权重从0改到0.4，解释为何这改变梯度而不是产生“更多正确标签”。
2. **推导：梯度不是数值。** 手算两项 KL 的梯度，再运行 `python -m unittest tests.test_posttraining_examples.DistillationTests` 对照有限差分。
3. **工程：蒸馏协议。** 写出学生/教师版本、词表与模板、温度、采样策略、mask、top-k来源、tail规则和有效监督token分母。
4. **研究：预算对照。** 设计同一初始化下 SFT、SFT+RL、SFT+OPD 三组对照，把示范生成、教师打分、环境执行和拒绝样本都计入总成本。

## 掌握标准

- 能在不看公式的情况下说清“谁生成前缀”和“谁给反馈”。
- 能指出 self-teacher 看到了哪些额外信息，以及这些信息为什么不能泄漏到学生测试输入。
- 能解释 top-1 KL 为0但完整分布差异很大的反例。
- 能区分本地数值测试、源码阅读、作者报告的实验与自己真正复现的训练。

**自测与答案要点。** “把教师生成的10万条答案做SFT是不是OPD？”不是，前缀来自离线示范。“相同模型能否当teacher？”可以，但需要反馈/示范等信息优势且停止教师梯度。“reverse KL必须用PPO吗？”不必须，固定前缀可直接计算全词表梯度；采样和异步版本则要解释具体估计器。

## 来源与下一步

- 基础：[GKD 论文](https://arxiv.org/html/2306.13649v3)、[Thinking Machines 作者解读](https://thinkingmachines.ai/blog/on-policy-distillation/)。
- 自蒸馏：[SDPO v2](https://arxiv.org/html/2601.20802v2)、[SDFT v2](https://arxiv.org/html/2601.19897v2)。
- 工程：[TRL v1.19.0 蒸馏文档](https://github.com/huggingface/trl/blob/39c749ed9ce139c594b4e8540fecd0b3cbcf19c9/docs/source/distillation_trainer.md)、[异步蒸馏](https://github.com/huggingface/trl/blob/39c749ed9ce139c594b4e8540fecd0b3cbcf19c9/docs/source/async_distillation_trainer.md)。
- 进阶：[后训练系统与实验设计](后训练系统与实验设计.md)、[2026研究进展](../frontiers/训练研究进展.md)；来源卡片保留确切版本和实际阅读范围。

[返回训练模块](../modules/训练.md)
