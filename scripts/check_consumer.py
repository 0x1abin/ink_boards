#!/usr/bin/env python3
"""Build the example in a clean application outside the board pack."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile

import yaml

from board_pack import ROOT, catalog, read, verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--git", type=Path, help="local repository, pinned to its HEAD commit")
    source.add_argument("--archive", type=Path, help="component archive")
    source.add_argument("--local", type=Path, help="component directory")
    parser.add_argument("--board", default="xteink_x4_pro")
    args = parser.parse_args()
    profile = catalog()[args.board]
    with tempfile.TemporaryDirectory(prefix="ink-consumer-") as tmp:
        app = Path(tmp) / "app"
        example_root = ROOT
        if args.archive:
            pack = Path(tmp) / "0x1abin__ink_boards"
            with tarfile.open(args.archive) as tar:
                tar.extractall(pack, filter="data")
            example_root = pack
            dep = {"version": read(pack / "idf_component.yml")["version"], "override_path": str(pack)}
        elif args.git:
            sha = subprocess.check_output(["git", "-C", args.git, "rev-parse", "HEAD"], text=True).strip()
            dep = {"git": str(args.git.resolve()), "version": sha}
            pack = app / "managed_components/ink_boards"
        else:
            pack = args.local.resolve()
            dep = {"path": str(pack)}
        shutil.copytree(example_root / "examples/board_info", app,
                        ignore=shutil.ignore_patterns("components", "build*", "managed_components",
                                                     "dependencies.lock", "sdkconfig*"))
        manifest = app / "main/idf_component.yml"
        data = read(manifest)
        deps = data["dependencies"]
        del deps["0x1abin/ink_boards"]
        deps["0x1abin/ink_boards" if args.archive else "ink_boards"] = dep
        manifest.write_text(yaml.safe_dump(data))
        env = dict(os.environ, IDF_TARGET=profile[0]["chip"])
        # BMGR Assist bootstraps BMGR itself, but may skip a Git board pack.
        # Resolve in a separate build so board defaults still apply to the first sdkconfig.
        if args.git:
            subprocess.run(["idf.py", "-B", "build-bootstrap", "-D", "SDKCONFIG=build-bootstrap/sdkconfig",
                            "reconfigure"], cwd=app, env=env, check=True)
        for command in (["bmgr", "-b", args.board], ["build"]):
            subprocess.run(["idf.py", *command], cwd=app, env=env, check=True)
        verify(app, pack, *profile, built=True)


if __name__ == "__main__":
    main()
