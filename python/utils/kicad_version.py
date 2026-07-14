"""Small runtime helpers for selecting KiCad file-format compatibility."""

import re
from typing import Tuple


def kicad_major_version(default: int = 10) -> int:
    """Return the loaded pcbnew major version, preserving KiCad 10 on uncertainty."""
    try:
        import pcbnew  # type: ignore

        match = re.match(r"\s*(\d+)", str(pcbnew.GetBuildVersion()))
        if match:
            return int(match.group(1))
    except Exception:
        pass
    return default


def schematic_format() -> Tuple[str, str]:
    """Return ``(format_version, generator_version)`` for the loaded KiCad."""
    if kicad_major_version() < 10:
        return "20250114", "9.0"
    return "20260101", "10.0"


def blank_schematic_template() -> str:
    """Return the bundled blank template compatible with the loaded KiCad."""
    return "minimal.kicad_sch" if kicad_major_version() < 10 else "blank.kicad_sch"
