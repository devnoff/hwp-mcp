from .patches import apply_patches

apply_patches()

from .server import main

__all__ = ["main"]
