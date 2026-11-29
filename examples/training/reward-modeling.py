"""奖励与验证器的标准库算例；不把代理奖励或教学分数当作真实质量。"""
import json
import math


def _finite(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} 必须是有限数值")
    return float(value)


def pairwise_reward_loss(chosen_score, rejected_score, preference=1.0):
    """Bradley–Terry 软标签交叉熵；平局可用0.5，但须先明确标注协议。"""
    margin = _finite(chosen_score, "chosen_score") - _finite(rejected_score, "rejected_score")
    preference = _finite(preference, "preference")
    if not math.isfinite(margin) or not 0 <= preference <= 1:
        raise ValueError("分数差须有限，偏好标签须位于[0,1]")
    if margin >= 0:
        probability = 1 / (1 + math.exp(-margin))
        loss = (1 - preference) * margin + math.log1p(math.exp(-margin))
    else:
        exponent = math.exp(margin)
        probability = exponent / (1 + exponent)
        loss = -preference * margin + math.log1p(exponent)
    gradient = probability - preference
    return {"probability": probability, "loss": loss,
            "grad_chosen": gradient, "grad_rejected": -gradient}


def _standardize(values, epsilon):
    mean = math.fsum(values) / len(values)
    deviation = math.sqrt(math.fsum((value - mean) ** 2 for value in values) / len(values))
    return [(value - mean) / (deviation + epsilon) for value in values]


def multi_reward_advantages(reward_heads, weights, mode="sum_then_normalize", epsilon=1e-8):
    """单提示组的两种归一化顺序；不含 GDPO 的后续跨提示 batch 归一化。"""
    if not isinstance(reward_heads, (list, tuple)) or not reward_heads:
        raise ValueError("reward_heads 必须为非空矩阵，行表示奖励维度")
    if not isinstance(weights, (list, tuple)) or len(weights) != len(reward_heads):
        raise ValueError("每个奖励维度需要一个权重")
    if any(not isinstance(head, (list, tuple)) or len(head) < 2 for head in reward_heads):
        raise ValueError("每个奖励维度须至少有两个 rollout")
    if len({len(head) for head in reward_heads}) != 1:
        raise ValueError("同一提示的各奖励维度必须对齐")
    rewards = [[_finite(value, "reward") for value in head] for head in reward_heads]
    weights = [_finite(weight, "weight") for weight in weights]
    if any(weight < 0 for weight in weights) or not any(weights):
        raise ValueError("奖励方向先转为越大越好，权重非负且至少一个非零")
    epsilon = _finite(epsilon, "epsilon")
    if epsilon <= 0:
        raise ValueError("epsilon 必须为正")
    raw = [math.fsum(weight * value for weight, value in zip(weights, column))
           for column in zip(*rewards)]
    if mode == "sum_then_normalize":
        advantages = _standardize(raw, epsilon)
    elif mode == "normalize_then_sum":
        normalized = [_standardize(head, epsilon) for head in rewards]
        advantages = [math.fsum(weight * value for weight, value in zip(weights, column))
                      for column in zip(*normalized)]
    else:
        raise ValueError("未知归一化顺序")
    return {"weighted_rewards": raw, "advantages": advantages, "mode": mode}


def verifier_audit(rewards, audit_labels, threshold=0.5):
    """None 表示验证器无有效输出；只报告覆盖率与独立审计一致性，不补成负奖励。"""
    if not isinstance(rewards, (list, tuple)) or not rewards or len(rewards) != len(audit_labels):
        raise ValueError("奖励与独立二值审计标签须为同长非空序列")
    threshold = _finite(threshold, "threshold")
    if not 0 <= threshold <= 1:
        raise ValueError("threshold 必须位于[0,1]")
    if any(isinstance(label, bool) or label not in (0, 1) for label in audit_labels):
        raise ValueError("audit_labels 必须使用0/1")
    checked = []
    for reward, label in zip(rewards, audit_labels):
        if reward is None:
            continue
        reward = _finite(reward, "reward")
        if not 0 <= reward <= 1:
            raise ValueError("本例仅审计[0,1]范围内的奖励")
        checked.append((reward, label))
    if not checked:
        return {"coverage": 0.0, "observed_mean": None, "agreement": None, "false_accepts": 0,
                "false_rejects": 0, "valid_count": 0}
    decisions = [(reward >= threshold, label) for reward, label in checked]
    return {"coverage": len(checked) / len(rewards),
            "observed_mean": math.fsum(reward for reward, _ in checked) / len(checked),
            "agreement": sum(decision == label for decision, label in decisions) / len(checked),
            "false_accepts": sum(decision and not label for decision, label in decisions),
            "false_rejects": sum(not decision and label for decision, label in decisions),
            "valid_count": len(checked)}


def demo():
    return {
        "pair": pairwise_reward_loss(math.log(3), 0),
        "sum_first": multi_reward_advantages([[1, 0, 0], [0, 100, 0]], [1, 1]),
        "normalize_first": multi_reward_advantages([[1, 0, 0], [0, 100, 0]], [1, 1], "normalize_then_sum"),
        "audit": verifier_audit([1, 1, 0, None], [1, 0, 0, 1]),
    }


if __name__ == "__main__":
    print(json.dumps(demo(), ensure_ascii=False, indent=2))
