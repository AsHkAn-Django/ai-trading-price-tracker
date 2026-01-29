import json
from pathlib import Path
from datetime import datetime, timezone


def write_last_success(outdir: str, meta: dict) -> None:
    Path(outdir).mkdir(parents=True, exist_ok=True)
    payload = {
        "ok": True,
        "timestamp_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        **meta,
    }
    (Path(outdir) / "last_success.json").write_text(
        json.dumps(payload, indent=2),
        encoding="utf-8",
    )