#!/usr/bin/env python3
"""Validate the release archive, then write its SHA-256 sidecar."""
import argparse
import hashlib
from pathlib import Path
import re
import tarfile
import tempfile
from urllib.parse import unquote, urlsplit

from board_pack import ROOT, catalog, read, require


def check_links(root):
    docs = [*root.glob("*.md"), *root.glob("docs/*.md"), *root.glob("examples/*/*.md")]
    for path in docs:
        for url in re.findall(r"\]\(([^)\s]+)\)", path.read_text(encoding="utf-8")):
            parts = urlsplit(url)
            if parts.scheme:
                continue
            dest = (path.parent / unquote(parts.path)).resolve() if parts.path else path
            require(dest.is_relative_to(root) and dest.exists(), f"{path}: broken link {url}")
            if parts.fragment and dest.suffix == ".md":
                headings = re.findall(r"^#+ (.+)$", dest.read_text(encoding="utf-8"), re.M)
                anchors = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                require(unquote(parts.fragment) in anchors, f"{path}: missing heading {url}")


def check_archive(root):
    manifest = read(ROOT / "idf_component.yml")
    require(read(root / "idf_component.yml") == manifest, "packaged manifest differs")
    version = manifest["version"]
    require(manifest["license"] == "MIT", "license mismatch")
    require(f"## {version} " in (root / "CHANGELOG.md").read_text(), "missing release notes")
    require({d.name for d in (root / "boards").iterdir()} == set(catalog()), "board set mismatch")
    expected = {"CMakeLists.txt", "LICENSE", "README.md", "README_ZH.md", "CHANGELOG.md",
                "idf_component.yml", ".gitignore", "API.md"}
    for pattern in ("boards/*/board_*.yaml", "boards/*/setup_device.c", "boards/*/sdkconfig.defaults.board",
                    "boards/*/Kconfig.projbuild", "include/internal/*.h", "docs/*.md", "examples/board_info/README.md",
                    "examples/board_info/CMakeLists.txt", "examples/board_info/main/*.c",
                    "examples/board_info/main/CMakeLists.txt", "examples/board_info/main/idf_component.yml"):
        expected.update(str(p.relative_to(ROOT)) for p in ROOT.glob(pattern) if p.is_file())
    actual = {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}
    require(expected == actual, f"unexpected or missing archive files: {sorted(expected ^ actual)}")
    for name in expected - {"idf_component.yml"}:
        require((root / name).read_bytes() == (ROOT / name).read_bytes(), f"stale {name}")
    example = root / "examples/board_info/main/idf_component.yml"
    dep = read(example)["dependencies"]["0x1abin/ink_boards"]
    require(dep["version"] == version and (example.parent / dep["override_path"]).resolve() == root,
            "bad example dependency")
    for name in ("README.md", "README_ZH.md"):
        text = (root / name).read_text()
        require(f'0x1abin/ink_boards: "{version}"' in text and f"version: v{version}" in text,
                f"version mismatch in {name}")
    check_links(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    archive = parser.parse_args().archive
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(archive) as tar:
            tar.extractall(tmp, filter="data")
        check_archive(Path(tmp).resolve())
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    line = f"{digest}  {archive.name}\n"
    archive.with_suffix(archive.suffix + ".sha256").write_text(line)
    print(line, end="")


if __name__ == "__main__":
    main()
