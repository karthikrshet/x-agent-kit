"""Print the files the autopilot owns (queue + state), from x-agent-kit.yml, for `git add`."""
import sys
from pathlib import Path

import yaml

cfg = Path(sys.argv[1] if len(sys.argv) > 1 else "x-agent-kit.yml")
raw = yaml.safe_load(cfg.read_text(encoding="utf-8")) if cfg.exists() else {}
ap = (raw or {}).get("autopilot", raw or {}) or {}
print(ap.get("queue_file", "x-queue.yaml"), ap.get("state_file", ".x-agent-kit/state.json"))
