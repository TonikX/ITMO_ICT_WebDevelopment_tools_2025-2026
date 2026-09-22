import sys
from pathlib import Path

LAB1_DIR = Path(__file__).resolve().parents[2] / "lab1"

if str(LAB1_DIR) not in sys.path:
    sys.path.insert(0, str(LAB1_DIR))

from app.models import ParsedPage  # noqa: E402

__all__ = ["LAB1_DIR", "ParsedPage"]
