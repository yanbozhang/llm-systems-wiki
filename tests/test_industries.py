import json
from pathlib import Path
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET

from scripts import industry_check, render_industry_map, source_library
from tests.test_source_library import SourceCase


ROOT = Path(__file__).resolve().parents[1]


class IndustryContractTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        for filename in ("industries/directions.json", "industries/progress.json", "knowledge/modules.json",
                         "knowledge/topics.json", "sources/manifest/sources.json"):
            path = self.root / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((ROOT / filename).read_bytes())
        for direction in self.rows("industries/directions.json"):
            path = self.root / direction["page"]
            path.parent.mkdir(parents=True)
            path.write_bytes((ROOT / direction["page"]).read_bytes())

    def rows(self, path):
        return json.loads((self.root / path).read_text())

    def save(self, path, rows):
        (self.root / path).write_text(json.dumps(rows, ensure_ascii=False))

    def test_repository_and_isolated_fixture_pass(self):
        self.assertEqual(industry_check.check(ROOT), [])
        self.assertEqual(industry_check.check(self.root), [])

    def test_industries_do_not_become_foundation_modules_or_topics(self):
        directions = self.rows("industries/directions.json")
        modules = {row["id"] for row in self.rows("knowledge/modules.json")}
        topics = {row["id"] for row in self.rows("knowledge/topics.json")}
        self.assertTrue({row["id"] for row in directions}.isdisjoint(modules | topics))
        for direction in directions:
            self.assertNotIn("weekday", direction)
            self.assertNotIn("unit_ids", direction)

    def test_duplicate_direction_ids_are_rejected(self):
        rows = self.rows("industries/directions.json")
        self.save("industries/directions.json", rows + [rows[0]])
        self.assertTrue(any("ID重复" in error for error in industry_check.check(self.root)))

    def test_unknown_foundation_topic_is_rejected(self):
        rows = self.rows("industries/directions.json")
        rows[0]["topic_ids"].append("not-a-topic")
        self.save("industries/directions.json", rows)
        self.assertTrue(any("topic_ids" in error for error in industry_check.check(self.root)))

    def test_no_foundation_rotation_or_unit_counts_on_industry(self):
        rows = self.rows("industries/directions.json")
        rows[0]["weekday"] = 0
        self.save("industries/directions.json", rows)
        self.assertTrue(any("轮换" in error for error in industry_check.check(self.root)))

    def test_unknown_withdrawn_or_duplicate_source_is_rejected(self):
        rows = self.rows("industries/progress.json")
        rows[0]["source_ids"] = ["unknown-source"]
        self.save("industries/progress.json", rows)
        self.assertTrue(any("source_ids" in error for error in industry_check.check(self.root)))
        rows[0]["source_ids"] = ["industry-alpamayo-edge"] * 2
        self.save("industries/progress.json", rows)
        self.assertTrue(any("source_ids" in error for error in industry_check.check(self.root)))
        rows[0]["source_ids"] = ["industry-alpamayo-edge"]
        self.save("industries/progress.json", rows)
        sources = self.rows("sources/manifest/sources.json")
        next(source for source in sources if source["id"] == "industry-alpamayo-edge")["status"] = "withdrawn"
        self.save("sources/manifest/sources.json", sources)
        self.assertTrue(any("source_ids" in error for error in industry_check.check(self.root)))

    def test_unknown_industry_and_evidence_type_are_rejected(self):
        rows = self.rows("industries/progress.json")
        rows[0]["industry"] = "missing"
        rows[1]["evidence_type"] = "independently_reproduced"
        self.save("industries/progress.json", rows)
        errors = industry_check.check(self.root)
        self.assertTrue(any("未知行业" in error for error in errors))
        self.assertTrue(any("证据类型" in error for error in errors))

    def test_future_publication_is_not_treated_as_current(self):
        rows = self.rows("industries/progress.json")
        rows[0]["published_at"] = "2026-12-10"
        self.save("industries/progress.json", rows)
        self.assertTrue(any("发布日期" in error for error in industry_check.check(self.root)))

    def test_unknown_publication_date_is_allowed_but_invalid_review_date_is_not(self):
        rows = self.rows("industries/progress.json")
        rows[0]["published_at"] = None
        self.save("industries/progress.json", rows)
        self.assertEqual(industry_check.check(self.root), [])
        rows[0]["checked_at"] = "2026-02-30"
        self.save("industries/progress.json", rows)
        self.assertTrue(any("核验日期" in error for error in industry_check.check(self.root)))

    def test_review_cannot_exceed_direction_snapshot(self):
        rows = self.rows("industries/progress.json")
        rows[0]["checked_at"] = "2026-12-01"
        self.save("industries/progress.json", rows)
        self.assertTrue(any("晚于行业快照" in error for error in industry_check.check(self.root)))

    def test_missing_anchor_and_missing_limitations_are_rejected(self):
        rows = self.rows("industries/progress.json")
        rows[0]["anchor"] = "missing"
        rows[0]["boundary"] = ""
        self.save("industries/progress.json", rows)
        errors = industry_check.check(self.root)
        self.assertTrue(any("锚点" in error for error in errors))
        self.assertTrue(any("boundary" in error for error in errors))

    def test_duplicate_anchor_is_rejected(self):
        rows = self.rows("industries/progress.json")
        rows[1]["anchor"] = rows[0]["anchor"]
        self.save("industries/progress.json", rows)
        self.assertTrue(any("锚点重复" in error for error in industry_check.check(self.root)))

    def test_path_traversal_is_rejected(self):
        rows = self.rows("industries/directions.json")
        rows[0]["page"] = "../outside.md"
        self.save("industries/directions.json", rows)
        self.assertTrue(any("越界" in error for error in industry_check.check(self.root)))

    def test_symlinked_document_is_rejected(self):
        rows = self.rows("industries/directions.json")
        path = self.root / rows[0]["page"]
        path.unlink()
        path.symlink_to(ROOT / rows[0]["page"])
        self.assertTrue(any("越界" in error for error in industry_check.check(self.root)))

    def test_non_object_rows_return_diagnostic(self):
        self.save("industries/progress.json", [None])
        self.assertTrue(any("对象数组" in error for error in industry_check.check(self.root)))

    def test_empty_required_section_is_not_filled_by_the_next_section(self):
        direction = self.rows("industries/directions.json")[0]
        path = self.root / direction["page"]
        body = re.sub(r"(## 先看结论[^\n]*\n)[\s\S]*?(?=\n## )", r"\1\n---\n", path.read_text(), count=1)
        path.write_text(body)
        self.assertTrue(any("实质章节 先看结论" in error for error in industry_check.check(self.root)))

    def test_source_ids_may_use_existing_source_contract_punctuation(self):
        sources = self.rows("sources/manifest/sources.json")
        sources.append({"id": "example.source_id", "status": "active"})
        self.save("sources/manifest/sources.json", sources)
        self.assertEqual(industry_check.check(self.root), [])

    def test_private_references_cannot_be_published_in_article(self):
        direction = self.rows("industries/directions.json")[0]
        path = self.root / direction["page"]
        path.write_text(path.read_text() + "\n[内部](https://example.larkoffice.com/docx/private)")
        self.assertTrue(any("内部参考" in error for error in industry_check.check(self.root)))

    def test_generated_svg_files_match_registry_and_are_accessible(self):
        for filename, content in render_industry_map.outputs(ROOT).items():
            self.assertEqual((ROOT / filename).read_text(), content)
            document = ET.fromstring(content)
            self.assertEqual(document.attrib["role"], "img")
            self.assertIsNotNone(document.find("{http://www.w3.org/2000/svg}title"))
            self.assertIsNotNone(document.find("{http://www.w3.org/2000/svg}desc"))
            self.assertNotIn("foreignObject", content)
            self.assertNotIn("<script", content)

    def test_generated_map_separates_the_two_dimensions(self):
        content = render_industry_map.taxonomy(ROOT)
        text = "".join(ET.fromstring(content).itertext())
        self.assertIn("底层知识", text)
        self.assertIn("行业方向", text)
        for direction in self.rows("industries/directions.json"):
            self.assertIn(direction["title"], text)

    def test_visual_generation_uses_media_feedback_not_robot_loop(self):
        direction = next(row for row in self.rows("industries/directions.json") if row["id"] == "image-video-generation")
        text = "".join(ET.fromstring(render_industry_map.architecture(direction)).itertext())
        self.assertIn("生成服务与离线训练分开", text)
        self.assertIn("生成工作流", text)
        self.assertIn("重新生成", text)
        self.assertNotIn("根据实际结果重新观察与修正", text)
        self.assertEqual(len(direction["architecture"]["stages"]), 4)

    def test_existing_industries_keep_their_physical_feedback(self):
        for direction in self.rows("industries/directions.json"):
            if direction["id"] == "image-video-generation":
                continue
            text = "".join(ET.fromstring(render_industry_map.architecture(direction)).itertext())
            self.assertIn("根据实际结果重新观察与修正", text)

    def test_custom_architecture_labels_reject_invalid_types(self):
        for invalid in ("", None, [], 3):
            with self.subTest(invalid=invalid):
                directions = self.rows("industries/directions.json")
                directions[-1]["architecture"]["feedback"] = invalid
                self.save("industries/directions.json", directions)
                self.assertTrue(any("feedback" in error for error in industry_check.check(self.root)))

    def test_visual_progress_and_sources_remain_in_the_industry_dimension(self):
        direction = next(row for row in self.rows("industries/directions.json") if row["id"] == "image-video-generation")
        entries = [row for row in self.rows("industries/progress.json") if row["industry"] == direction["id"]]
        self.assertGreaterEqual(len(entries), 4)
        self.assertTrue(all(set(row["source_ids"]).issubset(direction["source_ids"]) for row in entries))
        sources = {source["id"]: source for source in self.rows("sources/manifest/sources.json")}
        for identity in direction["source_ids"]:
            source = sources[identity]
            self.assertEqual(source["version"], "text-sha256:" + source["text_sha256"])
            self.assertTrue(source["native_version"])
            self.assertIn("2026-11-29", source["checked_at"])


class IndustrySourceTests(SourceCase):
    def test_source_cards_keep_industry_references_separate(self):
        self.save("industries/directions.json", [
            {"id": "driving", "title": "自动驾驶", "page": "industries/driving/README.md", "source_ids": ["code-b"]},
        ])
        self.save("industries/progress.json", [
            {"id": "progress", "industry": "driving", "source_ids": ["paper-a"]},
        ])
        source_library.materialize(self.root)
        index = source_library.read_json(self.root / "sources/library/index.json")
        code = next(row for row in index if row["id"] == "code-b")
        self.assertEqual(code["industry_ids"], ["driving"])
        self.assertEqual(code["topic_ids"], [])
        self.assertEqual(code["module_ids"], [])
        self.assertIn("行业方向中的使用", (self.root / code["path"]).read_text())
        self.assertEqual(source_library.check_library(self.root), [])
        code["industry_ids"] = ["other"]
        self.save("sources/library/index.json", index)
        self.assertTrue(any("行业来源关联" in error for error in source_library.check_library(self.root)))
