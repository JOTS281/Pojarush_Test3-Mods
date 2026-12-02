import json
import os
import subprocess

from common import REGISTRY, SITE, run, write_json

REPO = os.environ["REPO"]


def main():
    for path in sorted((REGISTRY / "huds").glob("*.json")):
        hud = json.loads(path.read_text(encoding="utf-8"))
        entries = [(k, f) for k, f in hud["files"].items() if f and "url" not in f]
        if not entries:
            continue
        sources = {k: SITE / f["path"] for k, f in entries}
        if not all(src.exists() for src in sources.values()):
            continue
        tag = f"hud-{hud['id']}"
        paths = [str(src) for src in sources.values()]
        if subprocess.run(["gh", "release", "view", tag, "-R", REPO], capture_output=True).returncode == 0:
            run(["gh", "release", "upload", tag, *paths, "-R", REPO, "--clobber"])
        else:
            run(["gh", "release", "create", tag, *paths, "-R", REPO, "--target", "main",
                 "--title", f"HUD {hud['name']}", "--notes", hud["summary"]])
        for key, f in entries:
            name = sources[key].name
            hud["files"][key] = {"name": name, "url": f"https://github.com/{REPO}/releases/download/{tag}/{name}",
                                 "size": f["size"], "sha256": f["sha256"]}
            sources[key].unlink()
        write_json(path, hud)
        print(f"{hud['id']}: moved to release {tag}")


if __name__ == "__main__":
    main()
