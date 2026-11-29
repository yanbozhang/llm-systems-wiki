"""固定前缀上的蒸馏教学模型；不调用模型、不生成轨迹、不执行真实训练。"""
import json
import math


def _numbers(values, name):
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError(f"{name} 必须是非空数值序列")
    if any(isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value)
           for value in values):
        raise ValueError(f"{name} 必须只包含有限数值")
    return [float(value) for value in values]


def _distribution(values, name):
    result = _numbers(values, name)
    if any(value <= 0 for value in result) or not math.isclose(math.fsum(result), 1, abs_tol=1e-9):
        raise ValueError(f"{name} 必须严格为正且归一化；零支持另行处理")
    return result


def _log_softmax(logits, temperature):
    maximum = max(logits)
    shifted = [(value - maximum) / temperature for value in logits]
    if not all(math.isfinite(value) for value in shifted):
        raise ValueError("缩放后的 logits 超出浮点表示范围")
    normalizer = math.log(math.fsum(math.exp(value) for value in shifted))
    return [value - normalizer for value in shifted]


def distillation_terms(student_logits, teacher_logits, direction="forward", temperature=1.0):
    """返回固定教师、固定前缀上的 KL 及学生 logits 的解析梯度，不额外乘 T²。"""
    student_logits = _numbers(student_logits, "student_logits")
    teacher_logits = _numbers(teacher_logits, "teacher_logits")
    if len(student_logits) != len(teacher_logits):
        raise ValueError("词表长度必须相同，且调用方须先核对 token ID 语义")
    temperature = _numbers([temperature], "temperature")[0]
    if temperature <= 0 or direction not in ("forward", "reverse"):
        raise ValueError("temperature 必须为正，direction 必须是 forward 或 reverse")
    student_logps = _log_softmax(student_logits, temperature)
    teacher_logps = _log_softmax(teacher_logits, temperature)
    student_probs = [math.exp(value) for value in student_logps]
    teacher_probs = [math.exp(value) for value in teacher_logps]
    if direction == "forward":
        loss = math.fsum(teacher * (teacher_logp - student_logp)
                         for teacher, teacher_logp, student_logp in
                         zip(teacher_probs, teacher_logps, student_logps))
        gradient = [(student - teacher) / temperature
                    for student, teacher in zip(student_probs, teacher_probs)]
    else:
        log_ratios = [student - teacher for student, teacher in zip(student_logps, teacher_logps)]
        loss = math.fsum(probability * ratio for probability, ratio in zip(student_probs, log_ratios))
        gradient = [probability * (ratio - loss) / temperature
                    for probability, ratio in zip(student_probs, log_ratios)]
    return {"loss": loss, "gradient": gradient, "student": student_probs, "teacher": teacher_probs}


def prefix_objective(prefix_weights, student_logits, teacher_logits, direction="forward"):
    """对明确给出的前缀分布求局部 KL 加权和；不对前缀采样概率求导。"""
    weights = _numbers(prefix_weights, "prefix_weights")
    if any(weight < 0 for weight in weights) or not math.isclose(math.fsum(weights), 1, abs_tol=1e-9):
        raise ValueError("prefix_weights 必须非负且归一化")
    if len(weights) != len(student_logits) or len(weights) != len(teacher_logits):
        raise ValueError("前缀、学生与教师列表必须对齐")
    terms = [distillation_terms(student, teacher, direction)
             for student, teacher in zip(student_logits, teacher_logits)]
    return {
        "loss": math.fsum(weight * term["loss"] for weight, term in zip(weights, terms)),
        "prefix_losses": [term["loss"] for term in terms],
        "weighted_gradients": [[weight * value for value in term["gradient"]]
                               for weight, term in zip(weights, terms)],
    }


def topk_distillation(student_probs, teacher_probs, indices, include_tail=True):
    """比较共同 top-k 支持上的 reverse KL；可合并尾部或仅比较条件分布。"""
    student = _distribution(student_probs, "student_probs")
    teacher = _distribution(teacher_probs, "teacher_probs")
    if len(student) != len(teacher):
        raise ValueError("词表长度不一致")
    if not isinstance(indices, (list, tuple)) or not indices:
        raise ValueError("indices 必须非空")
    if any(isinstance(index, bool) or not isinstance(index, int) or index < 0 or index >= len(student)
           for index in indices) or len(set(indices)) != len(indices):
        raise ValueError("indices 必须唯一且位于词表范围")
    if not isinstance(include_tail, bool):
        raise ValueError("include_tail 必须为 bool")
    selected = set(indices)
    selected_student = [student[index] for index in indices]
    selected_teacher = [teacher[index] for index in indices]
    student_mass, teacher_mass = math.fsum(selected_student), math.fsum(selected_teacher)
    if include_tail and len(indices) < len(student):
        selected_student.append(math.fsum(value for index, value in enumerate(student) if index not in selected))
        selected_teacher.append(math.fsum(value for index, value in enumerate(teacher) if index not in selected))
    elif not include_tail:
        selected_student = [value / student_mass for value in selected_student]
        selected_teacher = [value / teacher_mass for value in selected_teacher]
    loss = math.fsum(student_value * math.log(student_value / teacher_value)
                     for student_value, teacher_value in zip(selected_student, selected_teacher))
    full = math.fsum(student_value * math.log(student_value / teacher_value)
                     for student_value, teacher_value in zip(student, teacher))
    return {"loss": loss, "full_reverse_kl": full, "student_captured_mass": student_mass,
            "teacher_captured_mass": teacher_mass, "student_support": selected_student,
            "teacher_support": selected_teacher}


def demo():
    student = [[math.log(0.8), math.log(0.2)], [math.log(0.8), math.log(0.2)]]
    teacher = [[math.log(0.8), math.log(0.2)], [math.log(0.2), math.log(0.8)]]
    return {
        "teacher_prefixes": prefix_objective([1.0, 0.0], student, teacher),
        "student_prefixes": prefix_objective([0.6, 0.4], student, teacher),
        "forward": distillation_terms(student[1], teacher[1]),
        "reverse": distillation_terms(student[1], teacher[1], "reverse"),
        "conditional_topk": topk_distillation([0.1, 0.45, 0.45], [0.9, 0.05, 0.05], [0], False),
        "tail_bucket": topk_distillation([0.1, 0.45, 0.45], [0.9, 0.05, 0.05], [0]),
    }


if __name__ == "__main__":
    print(json.dumps(demo(), ensure_ascii=False, indent=2))
