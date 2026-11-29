import copy
import importlib.util
import json
import math
from pathlib import Path
import random
import re
import unittest

from tests.v1_entrypoint_support import assert_cli_matches_demo


ROOT = Path(__file__).resolve().parents[1]


def load_example(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), ROOT / "examples/training" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


distillation = load_example("distillation")
reward = load_example("reward-modeling")
systems = load_example("posttraining-systems")


class DistillationTests(unittest.TestCase):
    def test_forward_kl_and_gradient(self):
        result = distillation.distillation_terms([math.log(0.8), math.log(0.2)], [math.log(0.2), math.log(0.8)])
        self.assertAlmostEqual(result["loss"], 0.6 * math.log(4))
        self.assertAlmostEqual(result["gradient"][0], 0.6)
        self.assertAlmostEqual(result["gradient"][1], -0.6)

    def test_reverse_gradient_is_not_forward_gradient(self):
        result = distillation.distillation_terms([math.log(0.8), math.log(0.2)], [math.log(0.2), math.log(0.8)], "reverse")
        self.assertAlmostEqual(result["loss"], 0.6 * math.log(4))
        self.assertAlmostEqual(result["gradient"][0], 0.32 * math.log(4))
        self.assertAlmostEqual(sum(result["gradient"]), 0)

    def test_gradients_match_finite_differences_across_temperatures(self):
        generator = random.Random(2811)
        for direction in ("forward", "reverse"):
            for temperature in (0.3, 1.0, 2.0):
                for _ in range(12):
                    student = [generator.uniform(-3, 3) for _ in range(4)]
                    teacher = [generator.uniform(-3, 3) for _ in range(4)]
                    result = distillation.distillation_terms(student, teacher, direction, temperature)
                    for index, analytic in enumerate(result["gradient"]):
                        upper, lower = student.copy(), student.copy()
                        upper[index] += 1e-5
                        lower[index] -= 1e-5
                        finite_difference = (
                            distillation.distillation_terms(upper, teacher, direction, temperature)["loss"]
                            - distillation.distillation_terms(lower, teacher, direction, temperature)["loss"]
                        ) / 2e-5
                        self.assertAlmostEqual(analytic, finite_difference, places=7)

    def test_equal_distributions_have_zero_loss_and_gradient(self):
        for direction in ("forward", "reverse"):
            result = distillation.distillation_terms([2, -1, 0], [2, -1, 0], direction)
            self.assertAlmostEqual(result["loss"], 0)
            self.assertTrue(all(abs(value) < 1e-14 for value in result["gradient"]))

    def test_constant_logit_shift_changes_neither_loss_nor_gradient(self):
        baseline = distillation.distillation_terms([1, 2], [3, 1], "reverse")
        shifted = distillation.distillation_terms([101, 102], [-97, -99], "reverse")
        self.assertEqual(baseline, shifted)

    def test_log_space_keeps_extreme_finite_logits_stable(self):
        for direction in ("forward", "reverse"):
            result = distillation.distillation_terms([1000, -1000], [-1000, 1000], direction)
            self.assertTrue(math.isfinite(result["loss"]))
            self.assertEqual(result["loss"], 2000)

    def test_missing_error_prefix_is_not_learned_by_teacher_only_weights(self):
        result = distillation.demo()
        self.assertEqual(result["teacher_prefixes"]["loss"], 0)
        self.assertEqual(result["teacher_prefixes"]["weighted_gradients"][1], [0, 0])
        self.assertAlmostEqual(result["student_prefixes"]["loss"], 0.24 * math.log(4))
        self.assertAlmostEqual(result["student_prefixes"]["weighted_gradients"][1][0], 0.24)

    def test_conditional_top_one_can_hide_most_probability_mass(self):
        conditional = distillation.topk_distillation([0.1, 0.45, 0.45], [0.9, 0.05, 0.05], [0], False)
        tail = distillation.topk_distillation([0.1, 0.45, 0.45], [0.9, 0.05, 0.05], [0])
        self.assertEqual(conditional["loss"], 0)
        self.assertAlmostEqual(conditional["student_captured_mass"], 0.1)
        self.assertAlmostEqual(conditional["teacher_captured_mass"], 0.9)
        self.assertAlmostEqual(tail["loss"], 0.8 * math.log(9))

    def test_tail_bucket_is_a_lower_bound_not_always_equal_to_full_kl(self):
        result = distillation.topk_distillation([0.2, 0.7, 0.1], [0.2, 0.1, 0.7], [0])
        self.assertAlmostEqual(result["loss"], 0)
        self.assertGreater(result["full_reverse_kl"], 1)

    def test_topk_full_support_matches_full_kl(self):
        for include_tail in (True, False):
            result = distillation.topk_distillation([0.1, 0.2, 0.7], [0.2, 0.3, 0.5], [2, 0, 1], include_tail)
            self.assertAlmostEqual(result["loss"], result["full_reverse_kl"])

    def test_tail_lower_bound_randomized(self):
        generator = random.Random(42)
        for _ in range(50):
            student = [generator.random() + 0.01 for _ in range(6)]
            teacher = [generator.random() + 0.01 for _ in range(6)]
            student = [value / sum(student) for value in student]
            teacher = [value / sum(teacher) for value in teacher]
            result = distillation.topk_distillation(student, teacher, [0, 2, 4])
            self.assertLessEqual(result["loss"], result["full_reverse_kl"] + 1e-12)

    def test_invalid_logits_and_temperature(self):
        for values in ([], [math.nan], [math.inf], [True], ["1"]):
            with self.subTest(values=values), self.assertRaises(ValueError):
                distillation.distillation_terms(values, [1])
        for temperature in (0, -1, math.inf, True):
            with self.assertRaises(ValueError):
                distillation.distillation_terms([1], [1], temperature=temperature)
        with self.assertRaises(ValueError):
            distillation.distillation_terms([1, 2], [1])
        with self.assertRaises(ValueError):
            distillation.distillation_terms([1], [1], "unknown")

    def test_invalid_prefix_distributions(self):
        for weights in ([-0.1, 1.1], [0, 0], [0.5], [0.5, math.nan]):
            with self.subTest(weights=weights), self.assertRaises(ValueError):
                distillation.prefix_objective(weights, [[1], [1]], [[1], [1]])

    def test_invalid_topk_support_and_distributions(self):
        for indices in ([], [0, 0], [-1], [3], [True]):
            with self.subTest(indices=indices), self.assertRaises(ValueError):
                distillation.topk_distillation([0.4, 0.6], [0.5, 0.5], indices)
        for values in ([0, 1], [0.4, 0.4], [-0.5, 1.5], [math.nan, 1]):
            with self.assertRaises(ValueError):
                distillation.topk_distillation(values, [0.5, 0.5], [0])

    def test_distillation_does_not_mutate_inputs(self):
        arguments = ([0.3, 0.7], [[1, 2], [2, 1]], [[0, 1], [1, 0]])
        before = copy.deepcopy(arguments)
        distillation.prefix_objective(*arguments)
        self.assertEqual(arguments, before)


class RewardTests(unittest.TestCase):
    def test_bradley_terry_probabilities_and_gradients(self):
        result = reward.pairwise_reward_loss(math.log(3), 0)
        self.assertAlmostEqual(result["probability"], 0.75)
        self.assertAlmostEqual(result["loss"], math.log(4 / 3))
        self.assertAlmostEqual(result["grad_chosen"], -0.25)
        self.assertAlmostEqual(result["grad_rejected"], 0.25)

    def test_reward_offset_does_not_change_pairwise_model(self):
        baseline = reward.pairwise_reward_loss(2, 1)
        self.assertEqual(baseline, reward.pairwise_reward_loss(1002, 1001))

    def test_tie_is_not_a_perfect_hard_preference(self):
        result = reward.pairwise_reward_loss(0, 0, 0.5)
        self.assertEqual(result["grad_chosen"], 0)
        self.assertAlmostEqual(result["loss"], math.log(2))

    def test_extreme_pairwise_scores_are_stable(self):
        self.assertEqual(reward.pairwise_reward_loss(1000, 0)["loss"], 0)
        self.assertEqual(reward.pairwise_reward_loss(-1000, 0)["loss"], 1000)

    def test_pairwise_gradient_finite_difference(self):
        for chosen, rejected, preference in ((1.2, -2.3, 0.7), (-3, 1, 1), (1, 3, 0)):
            result = reward.pairwise_reward_loss(chosen, rejected, preference)
            finite_difference = (reward.pairwise_reward_loss(chosen + 1e-5, rejected, preference)["loss"]
                                 - reward.pairwise_reward_loss(chosen - 1e-5, rejected, preference)["loss"]) / 2e-5
            self.assertAlmostEqual(result["grad_chosen"], finite_difference, places=8)

    def test_normalization_order_changes_learning_signal(self):
        heads = [[1, 0, 0], [0, 100, 0]]
        summed = reward.multi_reward_advantages(heads, [1, 1])
        separated = reward.multi_reward_advantages(heads, [1, 1], "normalize_then_sum")
        self.assertLess(summed["advantages"][0], 0)
        self.assertGreater(separated["advantages"][0], 0)
        self.assertAlmostEqual(separated["advantages"][0], separated["advantages"][1], places=6)

    def test_constant_reward_head_adds_no_group_signal(self):
        result = reward.multi_reward_advantages([[3, 3, 3], [2, 2, 2]], [1, 2], "normalize_then_sum")
        self.assertEqual(result["advantages"], [0, 0, 0])

    def test_missing_verifier_is_not_a_zero_reward(self):
        result = reward.verifier_audit([1, None], [1, 0])
        self.assertEqual(result["coverage"], 0.5)
        self.assertEqual(result["observed_mean"], 1)
        self.assertEqual(result["valid_count"], 1)

    def test_false_accepts_and_rejects_are_separate(self):
        result = reward.verifier_audit([1, 0, 1, 0, None], [1, 1, 0, 0, 1])
        self.assertEqual(result["false_accepts"], 1)
        self.assertEqual(result["false_rejects"], 1)
        self.assertEqual(result["agreement"], 0.5)
        self.assertEqual(result["coverage"], 0.8)

    def test_all_missing_is_undefined_not_perfect_or_zero_quality(self):
        result = reward.verifier_audit([None, None], [0, 1])
        self.assertEqual(result["coverage"], 0)
        self.assertIsNone(result["agreement"])
        self.assertIsNone(result["observed_mean"])

    def test_invalid_pairwise_inputs(self):
        for preference in (-1, 2, math.nan, True):
            with self.assertRaises(ValueError):
                reward.pairwise_reward_loss(0, 0, preference)
        with self.assertRaises(ValueError):
            reward.pairwise_reward_loss(math.inf, 0)

    def test_invalid_multi_reward_inputs(self):
        for heads, weights in (([], []), ([[1]], [1]), ([[1, 2], [1]], [1, 1]),
                               ([[1, None]], [1]), ([[1, 2]], [-1]), ([[1, 2]], [0])):
            with self.subTest(heads=heads), self.assertRaises(ValueError):
                reward.multi_reward_advantages(heads, weights)
        with self.assertRaises(ValueError):
            reward.multi_reward_advantages([[0, 1]], [1], "unknown")

    def test_invalid_audit_inputs(self):
        for rewards, labels in (([], []), ([0], [0, 1]), ([2], [1]), ([math.nan], [0]), ([1], [2])):
            with self.subTest(rewards=rewards), self.assertRaises(ValueError):
                reward.verifier_audit(rewards, labels)


class PosttrainingSystemsTests(unittest.TestCase):
    def test_ratio_and_ess_have_known_solution(self):
        result = systems.importance_diagnostics([math.log(0.5)] * 2, [math.log(0.9), math.log(0.1)])
        self.assertAlmostEqual(result["weights"][0], 1.8)
        self.assertAlmostEqual(result["weights"][1], 0.2)
        self.assertAlmostEqual(result["ess"], 4 / 3.28)

    def test_identical_policies_have_full_effective_sample_size(self):
        result = systems.importance_diagnostics([-1, -2, -3], [-1, -2, -3])
        self.assertEqual(result["weights"], [1, 1, 1])
        self.assertEqual(result["ess_fraction"], 1)

    def test_clipping_changes_the_expectation(self):
        behavior = [0.5, 0.5]
        target = [0.9, 0.1]
        raw = systems.importance_diagnostics(list(map(math.log, behavior)), list(map(math.log, target)))
        clipped = systems.importance_diagnostics(list(map(math.log, behavior)), list(map(math.log, target)), cap=1)
        values = [1, 0]
        raw_expectation = sum(probability * weight * value for probability, weight, value in zip(behavior, raw["weights"], values))
        clipped_expectation = sum(probability * weight * value for probability, weight, value in zip(behavior, clipped["weights"], values))
        self.assertAlmostEqual(raw_expectation, 0.9)
        self.assertAlmostEqual(clipped_expectation, 0.5)
        self.assertEqual(clipped["clipped_count"], 1)

    def test_ess_computation_is_stable_for_tiny_weights(self):
        result = systems.importance_diagnostics([0, 0], [-1000, -1000])
        self.assertEqual(result["ess"], 2)

    def test_invalid_probability_inputs_and_ratios(self):
        for behavior, target in (([], []), ([-1], [-1, -2]), ([1], [-1]), ([-math.inf], [-1])):
            with self.assertRaises(ValueError):
                systems.importance_diagnostics(behavior, target)
        with self.assertRaises(ValueError):
            systems.importance_diagnostics([-1000], [0])
        with self.assertRaises(ValueError):
            systems.importance_diagnostics([-1], [-1], cap=0)

    def test_admission_preserves_policy_and_evidence_contract(self):
        result = systems.demo()["admission"]
        self.assertEqual(result["accepted"], ["fresh"])
        self.assertEqual(result["rejected"][0]["reasons"], ["stale_policy"])

    def test_future_or_unknown_policy_is_not_a_fresh_sample(self):
        records = [{"id": "future", "policy_version": 12}, {"id": "missing"}]
        result = systems.rollout_admission(records, 10, 2, "tok", "reward")
        self.assertIn("future_policy_version", result["rejected"][0]["reasons"])
        self.assertIn("missing_or_invalid_policy_version", result["rejected"][1]["reasons"])
        self.assertEqual(result["accepted"], [])

    def test_mismatched_tokenizer_reward_and_missing_logps_are_rejected(self):
        result = systems.rollout_admission([{"id": "bad", "policy_version": 10}], 10, 0, "tok", "judge")
        self.assertEqual(set(result["rejected"][0]["reasons"]),
                         {"tokenizer_mismatch", "reward_mismatch", "missing_behavior_logps", "unavailable_reward"})

    def test_duplicate_ids_are_not_silently_double_counted(self):
        with self.assertRaises(ValueError):
            systems.rollout_admission([{"id": "same"}, {"id": "same"}], 1, 1, "tok", "reward")
        for version in (-1, True, 0.5):
            with self.assertRaises(ValueError):
                systems.rollout_admission([], version, 1, "tok", "reward")

    def test_selection_prefers_retention_over_highest_new_score(self):
        result = systems.demo()["selection"]
        self.assertEqual(result["selected"], "retained")
        self.assertEqual(result["rejected"][0]["regressions"], ["code"])

    def test_selection_checks_each_capability_not_just_mean(self):
        candidate = {"id": "hides-drop", "new_score": 1, "prior": {"code": 0.6, "safety": 1},
                     "cost": 1, "split": "validation"}
        self.assertIsNone(systems.select_checkpoint([candidate], {"code": 0.8, "safety": 0.8})["selected"])

    def test_selection_rejects_final_test_data(self):
        candidate = {"id": "leak", "new_score": 1, "prior": {"code": 0.8}, "cost": 1, "split": "test"}
        with self.assertRaises(ValueError):
            systems.select_checkpoint([candidate], {"code": 0.8})

    def test_selection_budget_and_cost_tie_break(self):
        candidates = [{"id": identity, "new_score": 0.8, "prior": {"code": 0.8},
                       "cost": cost, "split": "validation"} for identity, cost in (("costly", 5), ("cheap", 2))]
        self.assertEqual(systems.select_checkpoint(candidates, {"code": 0.8})["selected"], "cheap")
        self.assertIsNone(systems.select_checkpoint(candidates, {"code": 0.8}, max_cost=1)["selected"])

    def test_selection_requires_complete_prior_panel(self):
        candidate = {"id": "missing", "new_score": 0.8, "prior": {}, "cost": 1, "split": "validation"}
        with self.assertRaises(ValueError):
            systems.select_checkpoint([candidate], {"code": 0.8})

    def test_functions_do_not_mutate_records(self):
        candidates = [{"id": "candidate", "new_score": 0.8, "prior": {"code": 0.8},
                       "cost": 1, "split": "validation"}]
        before = copy.deepcopy(candidates)
        systems.select_checkpoint(candidates, {"code": 0.8})
        self.assertEqual(candidates, before)

class PosttrainingIntegrationTests(unittest.TestCase):
    def test_new_examples_have_quiet_import_and_runnable_cli(self):
        for filename in ("distillation", "reward-modeling", "posttraining-systems"):
            with self.subTest(filename=filename):
                assert_cli_matches_demo(self, f"examples/training/{filename}.py")

    def test_document_examples_execute_with_the_published_functions(self):
        examples = (
            ("OnPolicy蒸馏与自蒸馏.md", distillation),
            ("奖励建模与可验证反馈.md", reward),
            ("后训练系统与实验设计.md", systems),
        )
        for filename, module in examples:
            markdown = (ROOT / "wiki/topics" / filename).read_text()
            blocks = re.findall(r"```python\n([\s\S]*?)```", markdown)
            self.assertEqual(len(blocks), 3, filename)
            for index, code in enumerate(blocks):
                with self.subTest(page=filename, block=index):
                    exec(compile(code, filename, "exec"), dict(vars(module)))

    def test_all_training_units_have_matching_capability_functions(self):
        units = {entry["id"]: entry for entry in json.loads((ROOT / "knowledge/units.json").read_text())}
        capabilities = json.loads((ROOT / "knowledge/capabilities.json").read_text())
        new_units = {identity for identity in units if identity.startswith(("opd-", "reward-", "posttrain-"))}
        covered = set()
        for capability in capabilities:
            if capability["module"] != "training":
                continue
            covered.update(capability["unit_ids"])
            for mapping in capability["example_functions"]:
                unit = units[mapping["unit_id"]]
                self.assertEqual(mapping["path"], unit["example"])
                self.assertEqual(mapping["function"], unit["function"])
                self.assertIn(mapping["path"], capability["example_paths"])
        self.assertTrue(new_units.issubset(covered))

    def test_new_sources_pin_versions_and_declare_reading_limits(self):
        sources = json.loads((ROOT / "sources/manifest/sources.json").read_text())
        selected = [source for source in sources if source["id"].startswith("pt26-")]
        self.assertEqual(len(selected), 37)
        for source in selected:
            with self.subTest(source=source["id"]):
                self.assertTrue(source["reading_scope"])
                self.assertTrue(source["native_version"])
                self.assertEqual(source["version"], "text-sha256:" + source["text_sha256"])
                if "arxiv.org" in source["url"]:
                    self.assertRegex(source["url"], r"/\d+\.\d+v\d+$")


if __name__ == "__main__":
    unittest.main()
