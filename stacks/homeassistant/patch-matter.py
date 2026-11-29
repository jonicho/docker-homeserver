#!/usr/bin/env python3
"""Install a patched copy of the built-in Matter integration that also exposes
`initial_press` and `short_release` events for multi-press buttons.

The copy lives in STAGE_DIR (a tmpfs); custom_components/matter links to it.
Exits non-zero on failure; the entrypoint then removes the link.

Usage: patch-matter.py [CONFIG_DIR [STAGE_DIR]]
"""

import importlib.metadata
import importlib.util
import json
import shutil
import sys
from pathlib import Path

# The patch is inserted between PREFIX and SUFFIX, which must occur exactly once.
PREFIX = """\
            for i in range(max_presses_supported):
                event_types.append(f"multi_press_{i + 1}")  # noqa: PERF401
"""
SUFFIX = """\
        elif feature_map & SwitchFeature.kMomentarySwitch:
"""
ADDITION = """\
            event_types.append("initial_press")
            if feature_map & SwitchFeature.kMomentarySwitchRelease:
                event_types.append("short_release")
"""


def log(msg: str) -> None:
    print(f"[patch-matter] {msg}", flush=True)


def main() -> None:
    config_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "/config")
    stage_dir = Path(sys.argv[2] if len(sys.argv) > 2 else "/patched-integrations")
    link = config_dir / "custom_components" / "matter"
    stage = stage_dir / "matter"

    ha_version = importlib.metadata.version("homeassistant")
    # find_spec on the top-level package doesn't import (i.e. run) it.
    spec = importlib.util.find_spec("homeassistant")
    if spec is None or spec.origin is None:
        raise RuntimeError("homeassistant package not found")
    src = Path(spec.origin).parent / "components" / "matter"
    if not (src / "event.py").is_file():
        raise RuntimeError(f"built-in Matter integration not found at {src}")

    if stage.exists():
        shutil.rmtree(stage)
    shutil.copytree(src, stage, ignore=shutil.ignore_patterns("__pycache__"))

    event_py = stage / "event.py"
    code = event_py.read_text()
    count = code.count(PREFIX + SUFFIX)
    if count != 1:
        raise RuntimeError(
            f"patch location found {count} times in matter/event.py of Home "
            f"Assistant {ha_version} (expected 1); upstream code changed"
        )
    code = code.replace(PREFIX + SUFFIX, PREFIX + ADDITION + SUFFIX)
    compile(code, str(event_py), "exec")
    event_py.write_text(code)

    manifest_json = stage / "manifest.json"
    manifest = json.loads(manifest_json.read_text())
    if manifest.get("domain") != "matter":
        raise RuntimeError("unexpected manifest.json in built-in Matter integration")
    # Custom integrations must have a version.
    manifest["version"] = ha_version
    manifest_json.write_text(json.dumps(manifest, indent=2) + "\n")

    link.parent.mkdir(parents=True, exist_ok=True)
    if link.is_symlink() or link.is_file():
        link.unlink()
    elif link.exists():
        shutil.rmtree(link)
    link.symlink_to(stage, target_is_directory=True)

    log(f"installed patched Matter integration from Home Assistant {ha_version}")


if __name__ == "__main__":
    try:
        main()
    except Exception as err:
        log(f"FAILED: {err!r}")
        sys.exit(1)
