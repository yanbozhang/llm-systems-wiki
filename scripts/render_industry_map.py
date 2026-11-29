"""从行业与知识清单生成双维度导航图及行业参考架构。"""
import argparse
from html import escape
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FONT = "Inter, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif"


def svg_start(width, height, title, description):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">',
        f'<title id="title">{escape(title)}</title><desc id="description">{escape(description)}</desc>',
        f'<rect width="{width}" height="{height}" rx="16" fill="#ffffff"/>',
        '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M1 1L9 5L1 9" fill="none" stroke="#596f88" stroke-width="1.5"/></marker></defs>',
        f'<g font-family="{FONT}" fill="#183654">',
        f'<text x="32" y="48" font-size="28" font-weight="700">{escape(title)}</text>',
    ]


def text(horizontal, vertical, content, size=18, color="#183654", center=False):
    return f'<text x="{horizontal}" y="{vertical}" font-size="{size}" fill="{color}" text-anchor="{"middle" if center else "start"}">{escape(content)}</text>'


def architecture(direction):
    data = direction["architecture"]
    parts = svg_start(1120, 690, data["title"], data["note"])
    parts.extend([
        text(32, 81, data.get("subtitle", "在线闭环与离线学习分开；颜色辅助分区，不替代职责说明"), 17, "#607286"),
        '<rect x="32" y="110" width="1056" height="56" rx="9" fill="#f6f8fc" stroke="#ccd6e3"/>',
        text(560, 145, data["entry"], 21, center=True),
        '<rect x="32" y="187" width="1056" height="278" rx="12" fill="#f7faff" stroke="#ccd6e3"/>',
        text(52, 219, data.get("stage_label", "运行系统 · 概念数据流"), 17),
    ])
    for index, stage in enumerate(data["stages"]):
        left = 54 + index * 263
        parts.extend([
            f'<rect x="{left}" y="258" width="223" height="100" rx="10" fill="#eef4ff" stroke="#728eb7"/>',
            text(left + 111.5, 298, stage["title"], 23, center=True),
            text(left + 111.5, 330, stage["detail"], 17, "#425a73", True),
        ])
        if index < len(data["stages"]) - 1:
            parts.append(f'<path d="M{left + 223} 308H{left + 258}" fill="none" stroke="#596f88" stroke-width="2" marker-end="url(#arrow)"/>')
    parts.extend([
        '<path d="M951 358V415H165V358" fill="none" stroke="#596f88" stroke-width="2" marker-end="url(#arrow)"/>',
        text(560, 438, data.get("feedback", "根据实际结果重新观察与修正"), 17, "#425a73", True),
        '<rect x="32" y="489" width="1056" height="57" rx="9" fill="#fff4e5" stroke="#d8a56b"/>',
        text(560, 524, data["guard"], 19, "#8b5219", True),
        '<rect x="32" y="571" width="1056" height="57" rx="9" fill="#f4effc" stroke="#aa91ce"/>',
        text(560, 606, data["offline"], 18, "#664492", True),
        text(32, 666, data["note"], 16, "#607286"),
        "</g></svg>",
    ])
    return "\n".join(parts) + "\n"


def taxonomy(root=ROOT):
    root = Path(root)
    modules = json.loads((root / "knowledge/modules.json").read_text())
    directions = json.loads((root / "industries/directions.json").read_text())
    height = max(600, 285 + len(modules) * 40, 260 + len(directions) * 88)
    parts = svg_start(1000, height, "同一知识库，两条组织轴", "底层知识按可复用原理分类；行业方向按场景分类，通过主题引用建立多对多关联。")
    parts.extend([
        text(32, 82, "行业按场景组织，不追加为底层知识模块", 18, "#607286"),
        f'<rect x="32" y="118" width="340" height="{height - 212}" rx="12" fill="#eef4ff" stroke="#728eb7"/>',
        f'<rect x="628" y="118" width="340" height="{height - 212}" rx="12" fill="#eaf7f5" stroke="#74aaa4"/>',
        text(56, 156, f"底层知识 · {len(modules)}个模块", 23),
        text(652, 156, f"行业方向 · {len(directions)}个场景", 23),
    ])
    for index, module in enumerate(modules):
        parts.append(text(56, 201 + index * 40, module["title"], 20))
    for index, direction in enumerate(directions):
        parts.append(text(652, 215 + index * 88, direction["title"], 24))
        parts.append(text(652, 242 + index * 88, direction["english"], 16, "#607286"))
    middle = height // 2
    parts.extend([
        f'<path d="M387 {middle}H610" fill="none" stroke="#596f88" stroke-width="2" stroke-dasharray="6 5"/>',
        text(500, middle - 34, "复用原理", 21, center=True),
        text(500, middle + 34, "关联主题 / 不重复计数", 16, "#607286", True),
        text(32, height - 54, "知识模块回答“怎样工作”；行业方向回答“在什么场景有效，证据到了哪一层”。", 18),
        text(32, height - 25, "行业场景的编辑边界不代表学术概念互斥；新方向按同一schema登记。", 16, "#607286"),
        "</g></svg>",
    ])
    return "\n".join(parts) + "\n"


def outputs(root=ROOT):
    root = Path(root)
    directions = json.loads((root / "industries/directions.json").read_text())
    return {
        "assets/行业方向地图.svg": taxonomy(root),
        **{f'assets/industry-{direction["id"]}.svg': architecture(direction) for direction in directions},
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    stale = []
    for filename, content in outputs().items():
        target = ROOT / filename
        if args.write and not args.check:
            target.write_text(content, encoding="utf-8")
        elif not target.is_file() or target.read_text(encoding="utf-8") != content:
            stale.append(filename)
    print("\n".join(stale) if stale else "行业方向地图与参考架构已同步")
    return int(bool(stale))


if __name__ == "__main__":
    raise SystemExit(main())
