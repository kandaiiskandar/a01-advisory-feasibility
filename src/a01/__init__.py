"""A01 research software package (P3.0 scaffold).

Research use only. This package does not produce operational maritime advice,
contains no validated maritime safety thresholds and performs no model inference.

P3.0 status: repository initialization only. The subpackages below are empty
placeholders for later, separately authorized phases (see IMPLEMENTATION_PLAN.md).
"""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__: str = version("a01-advisory-feasibility")
except PackageNotFoundError:  # pragma: no cover - only when run from an uninstalled tree
    __version__ = "0+unknown"

__all__ = ["__version__"]
