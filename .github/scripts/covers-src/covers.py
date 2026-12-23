"""Build 1280x640 cover images for the portfolio projects (also fit GitHub social previews)."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image

HERE = Path(__file__).parent
OUT = HERE / "covers"
OUT.mkdir(exist_ok=True)

DARK = "#0b3d2e"
MID = "#14523f"
GREEN = "#2e8b57"
LIGHT = "#d8f3e3"
WHITE = "#ffffff"
W, H, DPI = 12.8, 6.4, 100


def base(title, subtitle, chips, tag):
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    bg = fig.add_axes([0, 0, 1, 1])
    bg.set_xlim(0, 1)
    bg.set_ylim(0, 1)
    bg.axis("off")
    # vertical gradient
    grad = [[i] for i in range(256)]
    bg.imshow(
        grad,
        extent=[0, 1, 0, 1],
        aspect="auto",
        cmap=matplotlib.colors.LinearSegmentedColormap.from_list("g", [MID, DARK]),
        zorder=0,
    )
    bg.text(0.045, 0.86, tag.upper(), color=LIGHT, fontsize=12, fontweight="bold",
            family="DejaVu Sans", alpha=0.85)
    bg.text(0.045, 0.70, title, color=WHITE, fontsize=27, fontweight="bold",
            family="DejaVu Sans", va="center", linespacing=1.15)
    bg.text(0.045, 0.50, subtitle, color=LIGHT, fontsize=12.5, family="DejaVu Sans",
            va="center", linespacing=1.45)
    y = 0.31
    for label, value in chips:
        bg.add_patch(FancyBboxPatch((0.045, y - 0.035), 0.34, 0.07,
                                    boxstyle="round,pad=0.004,rounding_size=0.02",
                                    fc=GREEN, ec="none", alpha=0.9))
        bg.text(0.06, y, value, color=WHITE, fontsize=15, fontweight="bold", va="center")
        bg.text(0.375, y, label, color=LIGHT, fontsize=11.5, va="center", ha="right")
        y -= 0.085
    bg.text(0.045, 0.03, "github.com/gabcrrstt", color=LIGHT, fontsize=10, alpha=0.7)
    return fig


def panel(fig, img_path=None, crop=None):
    """White rounded card on the right with a picture inside."""
    card = fig.add_axes([0.43, 0.08, 0.54, 0.84])
    card.set_xlim(0, 1)
    card.set_ylim(0, 1)
    card.axis("off")
    card.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.03",
                                  fc=WHITE, ec="none", transform=card.transAxes))
    if img_path:
        im = Image.open(img_path).convert("RGB")
        if crop:
            im = im.crop(crop)
        ax = fig.add_axes([0.445, 0.11, 0.51, 0.78])
        ax.imshow(im)
        ax.set_aspect("auto")
        ax.axis("off")
    return card


def save(fig, name):
    path = OUT / name
    fig.savefig(path, dpi=DPI, facecolor=DARK)
    plt.close(fig)
    print("wrote", path)


# 1. Wildfire forecasting (TCC)
fig = base(
    "Wildfire forecasting\nin Rondônia",
    "Predicts daily fire hotspots in Porto Velho\nfrom INPE data (2015–2025).",
    [("R²", "0.788"), ("MAE (hotspots/day)", "112.9"), ("Random Forest", "best model")],
    "Undergraduate thesis · UNIR",
)
panel(fig, HERE / "tcc_real.png")
save(fig, "tcc-queimadas.png")

# 2. PIBIC fracture segmentation: bar chart from Table 1 of the final report
methods = ["FastGrowCut1", "FastGrowCut2", "FastCleverSeg1", "FastCleverSeg2", "CleverSeg1",
           "CleverSeg2", "BGrowth1", "BGrowth2", "GrowCut2"]
acc = [80.05, 86.58, 84.14, 87.52, 84.74, 87.62, 82.64, 87.12, 85.59]
fig = base(
    "Spine fracture\nsegmentation",
    "Compared 9 semi-automatic methods that\nsegment vertebrae on lumbar MRI scans.",
    [("FastCleverSeg2 accuracy", "87.5%"), ("FastCleverSeg2 run time", "0.039 s"),
     ("methods compared", "9")],
    "PIBIC research · UNIR · CNPq",
)
panel(fig)
ax = fig.add_axes([0.58, 0.16, 0.37, 0.68])
order = sorted(range(len(acc)), key=lambda i: acc[i])
colors = [GREEN if methods[i] == "FastCleverSeg2" else "#9ccfb3" for i in order]
ax.barh([methods[i] for i in order], [acc[i] for i in order], color=colors)
ax.set_xlim(75, 90)
for j, i in enumerate(order):
    ax.text(acc[i] + 0.2, j, f"{acc[i]:.1f}", va="center", fontsize=9, color=DARK)
ax.set_title("Mean accuracy (%)", fontsize=12, color=DARK, loc="left")
ax.tick_params(labelsize=9, colors=DARK)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
save(fig, "fracture-segmentation.png")

# 3. ENADE dashboard: real screenshot of the running app
fig = base(
    "ENADE 2023\ndashboard",
    "Brazil's higher-education quality scores,\nfilterable by state.",
    [("built with", "Dash"), ("charts", "Plotly"), ("data", "INEP")],
    "Data visualization",
)
panel(fig, HERE / "enade_full.png", crop=(0, 0, 1400, 1200))
save(fig, "enade-dashboard.png")

# 4. vagas-bot: pipeline diagram
fig = base(
    "vagas-bot",
    "Finds tech jobs 4 times a day on GitHub Actions\nand emails me a summary.",
    [("runs", "4× a day"), ("job sources", "5"), ("cost", "free")],
    "Automation · private repo",
)
card = panel(fig)
steps = [
    ("GitHub Actions", "cron, 4 times a day"),
    ("Collect", "Remotive · Gupy · Adzuna\nJooble · RSS feeds"),
    ("Filter", "stack words · remote or\nPorto Velho · already seen"),
    ("Email", "summary each run\n(dry run first)"),
]
for k, (head, body) in enumerate(steps):
    y = 0.80 - k * 0.22
    card.add_patch(FancyBboxPatch((0.12, y - 0.075), 0.76, 0.15,
                                  boxstyle="round,pad=0.01,rounding_size=0.03",
                                  fc=LIGHT, ec=GREEN, lw=2))
    card.text(0.17, y, head, fontsize=15, fontweight="bold", color=DARK, va="center")
    card.text(0.83, y, body, fontsize=10.5, color=DARK, va="center", ha="right")
    if k < len(steps) - 1:
        card.annotate("", xy=(0.5, y - 0.145), xytext=(0.5, y - 0.08),
                      arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=2.2))
save(fig, "vagas-bot.png")

# 5. Task management API: endpoint list
fig = base(
    "Task management\nAPI",
    "REST API for tasks with NestJS and TypeScript,\nfiltering by title and status.",
    [("framework", "NestJS"), ("language", "TypeScript"), ("endpoints", "5")],
    "Backend · study project",
)
card = panel(fig)
card.add_patch(FancyBboxPatch((0.06, 0.08), 0.88, 0.84, boxstyle="round,pad=0,rounding_size=0.03",
                              fc="#10231c", ec="none"))
rows = [("POST", "/task", "create a task"),
        ("GET", "/task?title=&status=", "list and filter"),
        ("GET", "/task/:id", "find one"),
        ("PUT", "/task", "update"),
        ("DELETE", "/task/:id", "remove")]
verb_color = {"POST": "#7ee2a8", "GET": "#8ecbff", "PUT": "#ffd479", "DELETE": "#ff8f8f"}
card.text(0.11, 0.84, "TaskController", color=LIGHT, fontsize=13, family="DejaVu Sans Mono",
          fontweight="bold")
for k, (verb, route, what) in enumerate(rows):
    y = 0.70 - k * 0.13
    card.text(0.11, y, verb, color=verb_color[verb], fontsize=14, family="DejaVu Sans Mono",
              fontweight="bold", va="center")
    card.text(0.31, y, route, color=WHITE, fontsize=13, family="DejaVu Sans Mono", va="center")
    card.text(0.89, y, what, color="#9fb8ad", fontsize=10.5, va="center", ha="right")
save(fig, "task-management-api.png")
