"""Shared, non-GUI plotting setup for the course notebooks and student work.

Import this module before NumPy, SciPy or pyplot. Thread limits are conservative
defaults, not a workaround for incompatible binary libraries. Never use
KMP_DUPLICATE_LIB_OK to conceal a conflicting OpenMP installation.
"""
from __future__ import annotations

import io
import os
from pathlib import Path
import site
import sys

# Keep small teaching workloads from oversubscribing notebook/CI machines.
# Explicit choices made before starting Python remain respected.
for _name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "TF_NUM_INTRAOP_THREADS", "TF_NUM_INTEROP_THREADS"):
    os.environ.setdefault(_name, "1")
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "4")

# Stable semantic assignments: append new names, do not reorder existing ones.
# Every category uses the original first colours in Crameri's batlowS sequence.
_CATEGORY_NAMES = (
    "buy", "sell", "hp_room_kw", "hp_water_kw", "ev_kw", "battery_charge_kw",
    "appliance_kw", "room_c", "comfort", "blocked", "daily", "seasonal",
    "local_search", "ev_home_probability", "ev_home_threshold", "pareto", "PPO", "rules",
)
COLORS: dict[str, tuple] = {}


def categorical_colors(count: int) -> list:
    """First n batlowS colours in the published S order (never resampled)."""
    from cmcrameri import cm
    if not isinstance(count, int) or not 0 <= count <= len(cm.batlowS.colors):
        raise ValueError(f"count must be an integer between 0 and {len(cm.batlowS.colors)}")
    return list(cm.batlowS.colors[:count])


def sequential_cmap():
    """batlow for ordered values; explicitly supply shared vmin/vmax for comparisons."""
    from cmcrameri import cm
    return cm.batlow


def configure_plotting(config_dir: str | Path | None = None):
    """Select Agg, explicit Crameri colours and return pyplot.

    Run this at the start of a fresh kernel, before importing pyplot. Agg renders
    PNGs without Qt/Tk or a GUI event loop; show_figure displays those PNGs in
    Jupyter. This reduces backend dependencies but cannot repair a broken NumPy,
    Matplotlib or OpenMP installation. Reject the wrong Python or enabled user
    site before importing Matplotlib; changing sys.path after startup is not safe.
    No silent palette/backend fallback is used.
    """
    if sys.version_info[:2] != (3, 11):
        raise RuntimeError(
            "The MOPES course requires Python 3.11; this interpreter is "
            f"{sys.version_info[0]}.{sys.version_info[1]} at {sys.executable}. "
            "Activate the energy-algorithmics environment and restart the registered "
            "Python (MOPES) kernel. Do not use the system Python kernel."
        )
    if site.ENABLE_USER_SITE:
        raise RuntimeError(
            "Python user-site packages are enabled and can override the MOPES environment. "
            "Activate the energy-algorithmics environment with PYTHONNOUSERSITE=1 set "
            "before Python starts, then restart the registered Python (MOPES) kernel "
            "created with --env PYTHONNOUSERSITE 1. Do not install course packages "
            "with pip --user or change sys.path to hide this error."
        )
    if config_dir is not None:
        directory = Path(config_dir).resolve()
        directory.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("MPLCONFIGDIR", str(directory))
    # Override an inherited GUI backend, including stale VS Code settings.
    os.environ["MPLBACKEND"] = "Agg"
    import matplotlib
    matplotlib.use("Agg", force=True)
    from cycler import cycler
    from cmcrameri import cm
    import matplotlib.pyplot as plt

    COLORS.update(zip(_CATEGORY_NAMES, categorical_colors(len(_CATEGORY_NAMES))))
    matplotlib.rcParams.update({
        "axes.prop_cycle": cycler(color=categorical_colors(10)),
        "image.cmap": "cmc.batlow",  # registered sequential cmap; no viridis default
        "figure.facecolor": "white", "axes.facecolor": "white",
        "axes.edgecolor": "black", "axes.labelcolor": "black", "text.color": "black",
        "xtick.color": "black", "ytick.color": "black", "grid.color": "0.8",
        "savefig.facecolor": "white", "savefig.dpi": 130,
    })
    plt.ioff()  # no GUI drawing or implicit inline duplicate display
    return plt


def runtime_info() -> dict:
    """Report the actual interpreter and backend, not the shell's default Python."""
    import matplotlib
    return {"python": sys.version.split()[0], "executable": sys.executable,
            "matplotlib": matplotlib.__version__, "backend": matplotlib.get_backend(),
            "user_site_enabled": site.ENABLE_USER_SITE,
            "categorical_palette": "Scientific colour maps / batlowS (original S order)",
            "sequential_palette": "Scientific colour maps / batlow (linear unless specified)"}


def _display_png(payload: bytes) -> None:
    # A plain CLI run should only save the file, not print binary/repr output.
    try:
        from IPython import get_ipython
        from IPython.display import Image, display
    except ImportError:
        return
    if get_ipython() is not None:
        display(Image(data=payload, format="png"))


def show_figure(figure=None, *, close: bool = True, dpi: int = 130) -> None:
    """Render one figure to a PNG and explicitly display it in IPython/Jupyter.

    No plt.show(), interactive backend or external window is involved. In scripts
    this just renders/closes the figure; use save_figure to keep its output.
    """
    import matplotlib.pyplot as plt
    fig = figure if figure is not None else plt.gcf()
    try:
        with io.BytesIO() as buffer:
            fig.savefig(buffer, format="png", dpi=dpi, bbox_inches="tight")
            _display_png(buffer.getvalue())
    finally:
        if close:
            plt.close(fig)


def save_figure(path: str | Path, figure=None, *, display: bool = True,
                close: bool = True, dpi: int = 130) -> Path:
    """Save a PNG and optionally display the same bytes in a notebook.

    Closing by default prevents figures accumulating during long benchmark runs.
    Explicit .png paths keep the saved file and notebook display consistent.
    """
    import matplotlib.pyplot as plt
    target = Path(path)
    if target.suffix.lower() != ".png":
        raise ValueError("save_figure expects a .png path")
    target.parent.mkdir(parents=True, exist_ok=True)
    fig = figure if figure is not None else plt.gcf()
    try:
        fig.savefig(target, format="png", dpi=dpi, bbox_inches="tight",
                    metadata={"Description": "Crameri batlowS categories; batlow ordered values."})
        if display:
            _display_png(target.read_bytes())
    finally:
        if close:
            plt.close(fig)
    return target
