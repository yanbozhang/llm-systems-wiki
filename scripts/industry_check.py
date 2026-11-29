"""独立校验行业维度、公开证据、基础关联与进展定位；不改变知识模块或周轮换。"""
import argparse
from datetime import date
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
IDENTITY = re.compile(r"[a-z0-9][a-z0-9._-]*")
EVIDENCE_TYPES = {"paper", "vendor_report", "engineering_documentation", "benchmark_protocol"}


def read_rows(root, relative):
    path = root / relative
    if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"{relative}: 路径越界或符号链接")
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError(f"{relative}: 必须是对象数组")
    identities = [row.get("id") for row in rows]
    if any(not isinstance(identity, str) or not IDENTITY.fullmatch(identity) for identity in identities):
        raise ValueError(f"{relative}: ID无效")
    if len(identities) != len(set(identities)):
        raise ValueError(f"{relative}: ID重复")
    return rows


def valid_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def check(root=ROOT):
    root = Path(root)
    errors = []
    try:
        directions = read_rows(root, "industries/directions.json")
        progress = read_rows(root, "industries/progress.json")
        modules = read_rows(root, "knowledge/modules.json")
        topics = read_rows(root, "knowledge/topics.json")
        sources = read_rows(root, "sources/manifest/sources.json")
    except (OSError, ValueError, TypeError) as error:
        return [str(error)]
    if not directions:
        errors.append("行业方向清单不能为空")
    by_industry = {row["id"]: row for row in directions}
    source_ids = {row["id"] for row in sources if row.get("status") == "active"}
    topic_ids = {row["id"] for row in topics}
    module_ids = {row["id"] for row in modules}
    if set(by_industry) & module_ids:
        errors.append("行业ID不得混入底层知识模块")
    pages, anchors = set(), {}

    def require_text(row, fields):
        for field in fields:
            if not isinstance(row.get(field), str) or not row[field].strip():
                errors.append(f'{row["id"]}: 缺少非空字段 {field}')

    def references(row, field, allowed):
        values = row.get(field)
        if (not isinstance(values, list) or not values
                or any(not isinstance(value, str) or value not in allowed for value in values)
                or len(set(values)) != len(values)):
            errors.append(f'{row["id"]}: {field}引用无效或重复')

    for direction in directions:
        identity = direction["id"]
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", identity):
            errors.append(f"{identity}: 行业路由ID只能使用小写字母、数字与连字符")
        require_text(direction, ("title", "english", "question", "summary", "english_summary", "page", "color"))
        for field in ("scope", "questions"):
            if not isinstance(direction.get(field), list) or not direction[field] or any(not isinstance(item, str) or not item.strip() for item in direction[field]):
                errors.append(f"{identity}: {field}必须是非空字符串列表")
        if not valid_date(direction.get("as_of")):
            errors.append(f"{identity}: 核验日期无效")
        if "weekday" in direction or "unit_ids" in direction:
            errors.append(f"{identity}: 行业不得套用知识模块轮换或知识点计数")
        references(direction, "source_ids", source_ids)
        references(direction, "topic_ids", topic_ids)
        page = direction.get("page")
        if not isinstance(page, str):
            continue
        destination = root / page
        if (page != f"industries/{identity}/README.md" or destination.is_symlink()
                or not destination.resolve().is_relative_to((root / "industries").resolve())
                or not destination.is_file() or page in pages):
            errors.append(f"{identity}: 行业正文缺失、越界或重复")
            continue
        pages.add(page)
        body = destination.read_text(encoding="utf-8")
        parts = re.split(r"^##\s+(.+)$", body, flags=re.M)
        sections = list(zip(parts[1::2], parts[2::2]))
        for heading in ("先看结论", "一个场景", "系统拆解", "进展与证据", "常见误区", "继续学习"):
            content = next((content for title, content in sections if title.startswith(heading)), "")
            if len(re.sub(r"[\W_]+", "", content)) < 40:
                errors.append(f"{identity}: 缺少实质章节 {heading}")
        headings = re.findall(r"^#{2,3} (.+)$", body, re.M)
        anchors[identity] = {heading.lower().replace(" ", "-") for heading in headings}
        if "larkoffice.com" in body or "bytedance.larkoffice" in body:
            errors.append(f"{identity}: 不应将内部参考链接发布到公开正文")
        architecture = direction.get("architecture")
        if not isinstance(architecture, dict):
            errors.append(f"{identity}: 缺少架构定义")
            continue
        for field in ("title", "entry", "guard", "offline", "note"):
            if not isinstance(architecture.get(field), str) or not architecture[field].strip():
                errors.append(f"{identity}: 架构缺少 {field}")
        for field in ("subtitle", "stage_label", "feedback"):
            if field in architecture and (not isinstance(architecture[field], str) or not architecture[field].strip()):
                errors.append(f"{identity}: 架构 {field} 必须为非空字符串")
        stages = architecture.get("stages")
        if not isinstance(stages, list) or len(stages) != 4 or any(not isinstance(stage, dict) or not all(isinstance(stage.get(field), str) and stage[field].strip() for field in ("title", "detail")) for stage in stages):
            errors.append(f"{identity}: 架构必须包含四个非空职责阶段")

    used_anchors = set()
    for entry in progress:
        require_text(entry, ("industry", "title", "question", "summary", "boundary", "anchor"))
        identity = entry["id"]
        industry = entry.get("industry")
        if not isinstance(industry, str) or industry not in by_industry:
            errors.append(f"{identity}: 未知行业")
            continue
        if not isinstance(entry.get("evidence_type"), str) or entry["evidence_type"] not in EVIDENCE_TYPES:
            errors.append(f"{identity}: 证据类型无效")
        if not valid_date(entry.get("checked_at")):
            errors.append(f"{identity}: 核验日期无效")
        elif valid_date(by_industry[industry].get("as_of")) and entry["checked_at"] > by_industry[industry]["as_of"]:
            errors.append(f"{identity}: 进展核验日期晚于行业快照")
        published = entry.get("published_at")
        if published is not None and (not valid_date(published) or (valid_date(entry.get("checked_at")) and published > entry["checked_at"])):
            errors.append(f"{identity}: 发布日期无效或晚于核验")
        references(entry, "source_ids", source_ids)
        anchor = entry.get("anchor")
        if not isinstance(anchor, str) or anchor not in anchors.get(industry, set()):
            errors.append(f"{identity}: 正文锚点不存在")
        elif (industry, anchor) in used_anchors:
            errors.append(f"{identity}: 进展锚点重复")
        else:
            used_anchors.add((industry, anchor))
    for identity in by_industry:
        if not any(entry.get("industry") == identity for entry in progress):
            errors.append(f"{identity}: 没有进展记录")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    errors = check(args.root)
    print("\n".join(errors) if errors else "行业维度、基础关联、公开证据与进展检查通过")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
