"""Utilities for simple reports."""

from .config import load_settings
from .stats import chunk, mean, percentile
from .text import truncate

__all__ = ["chunk", "load_settings", "mean", "percentile", "truncate"]
