"""Shared formatting for the report's export-quality charts."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

INK = "#152b44"
GREEN = "#27766a"
ORANGE = "#ce613f"


def figure(*args, **kwargs):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.labelcolor": INK,
                         "axes.titleweight": "bold", "text.color": INK, "axes.edgecolor": "#a7b5c6",
                         "grid.alpha": 0.24})
    return plt.subplots(*args, **kwargs)


def save(fig, path, source):
    fig.text(.025, .025, f"Nguồn: {source}", fontsize=8, color="#405572")
    fig.tight_layout(rect=(0.015, 0.065, .985, .98))
    fig.savefig(path, dpi=300, facecolor="white")
    plt.close(fig)


def format_numbers(axis):
    axis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:,.0f}".replace(",", ".")))
