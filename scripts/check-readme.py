"""Run the committed README in a fresh project without app sources."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile


URL = "https://github.com/magimetal/blood-skillmd.git"
ROOT = Path(__file__).resolve().parents[1]


def block(readme, heading):
    section = readme.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]
    return re.findall(r"(?m)^\x60{3}blood\n(.*?)^\x60{3}$", section, re.S)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--local", action="store_true", help="use a disposable Git copy of HEAD")
    mode.add_argument("--public", action="store_true", help="fetch HEAD from the public GitHub URL")
    args = parser.parse_args()

    # Keep the selected compiler, but ignore Git URL rewrites, credential helpers,
    # other Blood overrides and the caller's package cache.
    env = {k: v for k, v in os.environ.items()
           if k == "BLOOD_CC" or not k.startswith(("GIT_", "BLOOD_"))}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0",
               GIT_ALLOW_PROTOCOL="https:file" if args.local else "https", BLOOD_TOOLCHAIN_AUTO="0")

    def git(*argv):
        return subprocess.check_output(["git", *argv], cwd=ROOT, env=env, text=True)

    pin = git("rev-parse", "HEAD").strip()
    readme = git("show", f"{pin}:README.md")
    manifest = block(readme, "Install")
    if manifest.count(URL) != 1 or manifest.count("FULL_COMMIT_SHA") != 1:
        raise SystemExit("Expected the canonical GitHub source and one full-commit placeholder in Install")
    manifest = manifest.replace("FULL_COMMIT_SHA", pin)

    with tempfile.TemporaryDirectory(prefix="skillmd-readme-") as scratch:
        folder = Path(scratch).resolve()
        if any((p / name).exists() for p in folder.parents
               for name in (".git", "package.blood", "workspace.blood")):
            raise SystemExit("Set TMPDIR outside any Git checkout or Blood workspace")
        env["BLOOD_PKG_CACHE"] = str(folder / "cache")
        url = URL
        if args.local:
            bare = folder / "source.git"
            url = bare.as_uri()
            if "%" in url:
                raise SystemExit("Blood 0.0.30 cannot use this local Git URL; set TMPDIR without spaces or special characters")
            git("clone", "--quiet", "--bare", "--no-local", str(ROOT), str(bare))
            manifest = manifest.replace(URL, url)
            env["BLOOD_PKG_ALLOW_LOCAL"] = "1"

        demo = folder / "demo"
        demo.mkdir()
        package = demo / "package.blood"
        package.write_text(manifest, encoding="utf-8")
        (demo / "main.blood").write_text(block(readme, "Example"), encoding="utf-8")
        print(f"README consumer: {url} @ {pin}; project: {demo}; fresh package cache", flush=True)

        def blood(*argv, **kwargs):
            return subprocess.run(["blood", *argv], cwd=demo, env=env, check=True,
                                  stdin=subprocess.DEVNULL, **kwargs)

        blood("pkg", "lock")
        lock = demo / "package.lock"
        locked = lock.read_text(encoding="utf-8")
        records = [dict(re.findall(r"(?m)^\s+(\w+): (.+)$", record))
                   for record in re.findall(r"LockedDep\s*\{([^{}]*)\}", locked)]
        packages = {record["name"]: record for record in records}
        skillmd = packages.get('"skillmd"', {})
        if len(records) != 2 or set(packages) != {'"skillmd"', '"yaml"'} or (
            skillmd.get("version"), skillmd.get("url"), skillmd.get("commit"),
            skillmd.get("path", '"."'), skillmd.get("caps")
        ) != ('"0.1.1"', f'"{url}"', f'"{pin}"', '"."', "[.Fs]") or any(
            key in skillmd for key in ("ref", "test_caps", "allow_ffi", "allow_callbacks")
        ) or ".Env" in locked:
            raise SystemExit(f"Unexpected version, source or grants in the README consumer lock:\n{locked}")
        print(locked, end="", flush=True)

        # A source-free unknown dependency must not resolve from this project.
        extra = 'deps: [Dep { name: "skillmd_readme_missing_dependency" }, '
        package.write_text(manifest.replace("deps: [", extra, 1), encoding="utf-8")
        try:
            blood("pkg", "lock", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        except subprocess.CalledProcessError as error:
            print(f"Unknown-dependency negative control (exit {error.returncode}): {error.output}", flush=True)
            if "skillmd_readme_missing_dependency" not in error.output:
                raise
        else:
            raise SystemExit("Unexpectedly resolved skillmd_readme_missing_dependency in the independent project")
        package.write_text(manifest, encoding="utf-8")
        blood("pkg", "lock")
        if lock.read_text(encoding="utf-8") != locked:
            raise SystemExit("Consumer lock changed after removing the negative control")
        blood("check")
        blood("run", "--release", "--frozen")


if __name__ == "__main__":
    main()
