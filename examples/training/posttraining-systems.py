"""后训练样本契约、概率比与验证集选点的教学算例；不是训练调度器。"""
import json
import math


def _finite(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} 必须为有限数值")
    return float(value)


def importance_diagnostics(behavior_logps, target_logps, cap=None):
    """有限已采样动作的比值与ESS；裁剪/自归一化会改变估计量。"""
    if not isinstance(behavior_logps, (list, tuple)) or not behavior_logps or len(behavior_logps) != len(target_logps):
        raise ValueError("两组 log 概率必须同长且非空")
    behavior = [_finite(value, "behavior_logp") for value in behavior_logps]
    target = [_finite(value, "target_logp") for value in target_logps]
    if any(value > 0 for value in behavior + target):
        raise ValueError("log 概率不能为正")
    if cap is not None:
        cap = _finite(cap, "cap")
        if cap <= 0:
            raise ValueError("cap 必须为正")
    log_ratios = [new - old for new, old in zip(target, behavior)]
    if any(not math.isfinite(value) for value in log_ratios):
        raise ValueError("log 比值超出浮点表示范围")
    clipped_logs = [min(value, math.log(cap)) if cap is not None else value for value in log_ratios]
    if max(clipped_logs) > 700:
        raise ValueError("比值过大；保留log空间或重新设计采样，不静默溢出")
    weights = [math.exp(value) for value in clipped_logs]
    maximum = max(clipped_logs)
    scaled = [math.exp(value - maximum) for value in clipped_logs]
    effective_size = math.fsum(scaled) ** 2 / math.fsum(value * value for value in scaled)
    return {"log_ratios": log_ratios, "weights": weights, "ess": effective_size,
            "ess_fraction": effective_size / len(weights),
            "clipped_count": sum(value > math.log(cap) for value in log_ratios) if cap is not None else 0}


def rollout_admission(records, learner_version, max_lag, tokenizer_revision, reward_revision):
    """只做显式元数据门禁；通过不意味着奖励正确、概率一致或可无偏更新。"""
    if any(isinstance(value, bool) or not isinstance(value, int) or value < 0
           for value in (learner_version, max_lag)):
        raise ValueError("版本号与允许滞后必须为非负整数")
    if not tokenizer_revision or not reward_revision:
        raise ValueError("必须固定 tokenizer 和 reward 版本")
    if not isinstance(records, (list, tuple)):
        raise ValueError("records 必须是序列")
    accepted, rejected, seen = [], [], set()
    for record in records:
        if not isinstance(record, dict) or not isinstance(record.get("id"), str) or not record["id"]:
            raise ValueError("每条记录需要非空字符串 id")
        identity = record["id"]
        if identity in seen:
            raise ValueError("rollout id 不得重复")
        seen.add(identity)
        reasons = []
        version = record.get("policy_version")
        if isinstance(version, bool) or not isinstance(version, int) or version < 0:
            reasons.append("missing_or_invalid_policy_version")
        elif version > learner_version:
            reasons.append("future_policy_version")
        elif learner_version - version > max_lag:
            reasons.append("stale_policy")
        if record.get("tokenizer_revision") != tokenizer_revision:
            reasons.append("tokenizer_mismatch")
        if record.get("reward_revision") != reward_revision:
            reasons.append("reward_mismatch")
        if record.get("behavior_logps_present") is not True:
            reasons.append("missing_behavior_logps")
        if record.get("verifier_status") != "valid":
            reasons.append("unavailable_reward")
        if reasons:
            rejected.append({"id": identity, "reasons": reasons})
        else:
            accepted.append(identity)
    return {"accepted": accepted, "rejected": rejected}


def select_checkpoint(candidates, baseline_prior, max_drop=0.02, max_cost=None):
    """仅对独立验证集选点：各旧能力都满足容许退化，再最大化新任务得分。"""
    if not isinstance(baseline_prior, dict) or not baseline_prior:
        raise ValueError("需要非空旧能力基线字典")
    baseline = {name: _finite(value, "baseline") for name, value in baseline_prior.items()}
    max_drop = _finite(max_drop, "max_drop")
    if max_drop < 0 or any(not 0 <= value <= 1 for value in baseline.values()):
        raise ValueError("基线须位于[0,1]，退化容许值须非负")
    if max_cost is not None:
        max_cost = _finite(max_cost, "max_cost")
        if max_cost < 0:
            raise ValueError("预算不能为负")
    if not isinstance(candidates, (list, tuple)):
        raise ValueError("候选必须是序列")
    eligible, rejected, identities = [], [], set()
    for candidate in candidates:
        if not isinstance(candidate, dict):
            raise ValueError("候选必须是字典")
        identity = candidate.get("id")
        if not isinstance(identity, str) or not identity or identity in identities:
            raise ValueError("候选 id 必须为唯一非空字符串")
        identities.add(identity)
        if candidate.get("split") != "validation":
            raise ValueError("选点只能使用validation，不能读取最终test")
        prior = candidate.get("prior")
        if not isinstance(prior, dict) or set(prior) != set(baseline):
            raise ValueError("旧能力集合必须与基线完全一致")
        prior = {name: _finite(value, "prior") for name, value in prior.items()}
        new_score = _finite(candidate.get("new_score"), "new_score")
        cost = _finite(candidate.get("cost"), "cost")
        if cost < 0 or any(not 0 <= value <= 1 for value in [new_score, *prior.values()]):
            raise ValueError("得分须位于[0,1]，成本须非负")
        regressions = [name for name, value in prior.items() if value + max_drop + 1e-12 < baseline[name]]
        if regressions or (max_cost is not None and cost > max_cost):
            rejected.append({"id": identity, "regressions": regressions, "over_budget": max_cost is not None and cost > max_cost})
        else:
            eligible.append((new_score, -cost, identity))
    winner = max(eligible)[2] if eligible else None
    return {"selected": winner, "eligible": [entry[2] for entry in eligible], "rejected": rejected}


def demo():
    records = [
        {"id": "fresh", "policy_version": 8, "tokenizer_revision": "tok-v1", "reward_revision": "judge-v1",
         "behavior_logps_present": True, "verifier_status": "valid"},
        {"id": "old", "policy_version": 2, "tokenizer_revision": "tok-v1", "reward_revision": "judge-v1",
         "behavior_logps_present": True, "verifier_status": "valid"},
    ]
    candidates = [
        {"id": "highest-new", "new_score": 0.9, "prior": {"code": 0.55, "safety": 0.9}, "cost": 4, "split": "validation"},
        {"id": "retained", "new_score": 0.86, "prior": {"code": 0.79, "safety": 0.89}, "cost": 3, "split": "validation"},
    ]
    return {
        "ratios": importance_diagnostics([math.log(0.5)] * 2, [math.log(0.9), math.log(0.1)]),
        "clipped": importance_diagnostics([math.log(0.5)] * 2, [math.log(0.9), math.log(0.1)], cap=1),
        "admission": rollout_admission(records, 10, 3, "tok-v1", "judge-v1"),
        "selection": select_checkpoint(candidates, {"code": 0.8, "safety": 0.9}),
    }


if __name__ == "__main__":
    print(json.dumps(demo(), ensure_ascii=False, indent=2))
