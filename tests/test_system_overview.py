import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read_text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def read_json(path):
    return json.loads(read_text(path))


class SystemOverviewTests(unittest.TestCase):
    def test_bilingual_readmes_link_to_the_same_content(self):
        def local_targets(filename):
            return {
                target
                for target in re.findall(r"\]\(([^)]+)\)", read_text(filename))
                if not target.startswith("https://") and target not in {"README.md", "README.en.md"}
            }

        self.assertEqual(local_targets("README.md"), local_targets("README.en.md"))
        self.assertIn("[English](README.en.md)", read_text("README.md"))
        self.assertIn("[简体中文](README.md)", read_text("README.en.md"))

    def test_overviews_cover_every_module_and_industry_without_changing_taxonomy(self):
        modules = read_json("knowledge/modules.json")
        industries = read_json("industries/directions.json")
        topics = read_json("knowledge/topics.json")
        units = read_json("knowledge/units.json")
        pages = ("README.md", "README.en.md", "docs/大模型持续学习知识库.md")
        for filename in pages:
            document = read_text(filename)
            with self.subTest(page=filename):
                module_rows = [
                    row for row in document.splitlines()
                    if row.startswith("|") and "wiki/modules/" in row
                ]
                industry_rows = [
                    row for row in document.splitlines()
                    if row.startswith("|") and re.search(r"industries/[^/]+/README\.md", row)
                ]
                self.assertEqual(len(module_rows), len(modules))
                self.assertEqual(len(industry_rows), len(industries))
                for module in modules:
                    row = next(row for row in module_rows if module["page"] in row)
                    topic_ids = {topic["id"] for topic in topics if topic["module"] == module["id"]}
                    unit_count = sum(unit["topic"] in topic_ids for unit in units)
                    self.assertIn(f"| {len(topic_ids)} / {unit_count} |", row)
                for industry in industries:
                    self.assertTrue(any(industry["page"] in row for row in industry_rows))

    def test_readme_counts_match_authoritative_registries(self):
        module_count = len(read_json("knowledge/modules.json"))
        topic_count = len(read_json("knowledge/topics.json"))
        unit_count = len(read_json("knowledge/units.json"))
        industry_count = len(read_json("industries/directions.json"))
        self.assertIn(
            f"{module_count} 个底层模块 · {topic_count} 个主题 · {unit_count} 个知识点 · {industry_count} 个行业方向",
            read_text("README.md"),
        )
        self.assertIn(
            f"{module_count} foundation modules · {topic_count} topics · {unit_count} knowledge units · {industry_count} industry directions",
            read_text("README.en.md"),
        )
        self.assertIn(
            f"{module_count}个模块、{topic_count}个主题、{unit_count}个知识点",
            read_text("docs/大模型持续学习知识库.md"),
        )

    def test_introductions_describe_the_system_instead_of_edit_batches(self):
        pages = (
            "README.md", "README.en.md", "docs/大模型持续学习知识库.md",
            "docs/仓库导览.md", "docs/README.md", "knowledge/README.md",
            "wiki/README.md", "wiki/frontiers/README.md", "industries/README.md",
            "sources/README.md", "examples/README.md", "web/README.md", "web/DESIGN.md",
            "docs/知识点索引.md", "docs/能力地图.md", "docs/系统学习资源指南.md",
        )
        for filename in pages:
            with self.subTest(page=filename):
                matches = re.findall(
                    r"本轮|本次整理|本版|历史\s*v\d|后训练新增|The update adds|The new reading collection|(?m:^New:)",
                    read_text(filename),
                )
                self.assertEqual(matches, [], filename)

    def test_research_index_has_one_row_per_foundation_module(self):
        frontiers = read_json("knowledge/frontiers.json")
        document = read_text("wiki/frontiers/README.md")
        rows = [
            row for row in document.splitlines()
            if row.startswith("|") and "研究进展.md)" in row
        ]
        self.assertEqual(len(rows), len(frontiers))
        for frontier in frontiers:
            self.assertTrue(any(Path(frontier["page"]).name in row for row in rows))
