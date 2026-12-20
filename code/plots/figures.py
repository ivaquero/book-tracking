"""Write notebook figures to the Typst book's ``images/`` directory.

Notebook plotting cells call :func:`save_figure` after drawing a figure; the
helper resolves the repository root from this package (or the
``BLOG_FILTERS_IMAGES_DIR`` environment variable) so it works regardless of the
kernel's working directory, which for marimo execution is the repository root.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_IMAGE_DIR = REPO_ROOT / "images"


def image_dir(directory: Path | str | None = None) -> Path:
    """Return the directory that receives exported figures."""

    if directory is not None:
        return Path(directory)
    override = os.environ.get("BLOG_FILTERS_IMAGES_DIR")
    if override:
        return Path(override)
    return DEFAULT_IMAGE_DIR


def save_figure(
    name: str,
    fig: Figure | None = None,
    *,
    directory: Path | str | None = None,
    **savefig_kwargs: Any,
) -> Path:
    """Save ``fig`` (default: current figure) as ``images/<name>``.

    Parameters
    ----------
    name
        Output file name, with or without the ``.png`` suffix.
    fig
        Figure to export; defaults to ``matplotlib.pyplot.gcf()``.
    directory
        Explicit output directory, overriding the repository default.
    **savefig_kwargs
        Forwarded to :meth:`matplotlib.figure.Figure.savefig`;
        ``bbox_inches="tight"`` is applied unless overridden.
    """

    filename = name if name.endswith(".png") else f"{name}.png"
    target = image_dir(directory) / filename
    target.parent.mkdir(parents=True, exist_ok=True)
    figure = plt.gcf() if fig is None else fig
    savefig_kwargs.setdefault("bbox_inches", "tight")
    figure.savefig(target, **savefig_kwargs)
    return target
