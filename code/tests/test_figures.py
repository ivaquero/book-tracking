"""Tests for the notebook-to-Typst figure export helper."""

from pathlib import Path

import matplotlib.pyplot as plt

from plots import figures


def test_save_figure_writes_png(tmp_path: Path) -> None:
    fig, ax = plt.subplots()
    ax.plot([0, 1], [0, 1])

    output = figures.save_figure("demo", fig=fig, directory=tmp_path)
    plt.close(fig)

    assert output == tmp_path / "demo.png"
    assert output.is_file()
    assert output.stat().st_size > 0


def test_save_figure_accepts_png_suffix(tmp_path: Path) -> None:
    fig, ax = plt.subplots()
    ax.plot([0, 1], [1, 0])

    output = figures.save_figure("demo.png", fig=fig, directory=tmp_path)
    plt.close(fig)

    assert output.name == "demo.png"


def test_image_dir_honors_environment_override(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("BLOG_FILTERS_IMAGES_DIR", str(tmp_path))

    assert figures.image_dir() == tmp_path
    assert figures.image_dir(tmp_path / "explicit") == tmp_path / "explicit"
