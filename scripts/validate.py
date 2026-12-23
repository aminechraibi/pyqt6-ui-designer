"""Validate the installed tree from any working directory."""

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(name):
    path = (ROOT / name).resolve(strict=True)
    path.relative_to(ROOT)
    if not path.is_file():
        raise ValueError(name)
    return path


def read(name):
    return require(name).read_text(encoding="utf-8")


def main():
    version = read("VERSION").strip()
    if not re.fullmatch(r"(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}", version):
        raise ValueError("Expected a stable SemVer number")
    if not read("CHANGELOG.md").startswith(f"# Changelog\n\n## {version} "):
        raise ValueError("Missing current changelog entry")
    manifest = read("SKILL.md")
    if not manifest.startswith("---\nname: pyqt6-ui-designer\ndescription: "):
        raise ValueError("Invalid skill header")
    for name in re.findall(r'`"references", "([^"]+)"`', manifest):
        require(Path("references") / name)
    for file in [
        *ROOT.glob("*.md"),
        *(ROOT / "references").glob("*.md"),
        *(ROOT / "docs").glob("*.md"),
    ]:
        data = read(file)
        for target in re.findall(r"\]\(([^)]+)\)", data):
            if not target.startswith(("https://", "#")):
                require(file.parent / target.split("#")[0])
        for parts in re.findall(r'resource\(("[^"]+"(?:, "[^"]+")+)\)', data):
            require(Path(*ast.literal_eval(parts)))
        for module in re.findall(r"`(\w+\.py)`", data):
            require(Path("examples") / module)
    from xml.etree import ElementTree

    for svg in (ROOT / "assets").glob("*.svg"):
        if not ElementTree.parse(svg).getroot().tag.endswith("svg"):
            raise ValueError(svg)
    for file in (ROOT / "examples").glob("*.py"):
        for node in ast.walk(ast.parse(read(file))):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id in ("icon", "asset", "icon_button", "titled")
            ):
                if node.args and isinstance(node.args[0], ast.Constant):
                    require(Path("assets") / (node.args[0].value + ".svg"))
    for file in ("README.md", ".github/FUNDING.yml"):
        if "https://ko-fi.com/P5P21ZQGK2" not in read(file):
            raise ValueError(file)
    print(f"Validated skill {version}, internal links and resources")


if __name__ == "__main__":
    main()
