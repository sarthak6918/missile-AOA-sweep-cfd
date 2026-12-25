"""Rebuild results/missile_aoa_results_M2_mach2.csv and the two line figures."""
import csv, math
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[1]
LREF, LBODY, XREF = 0.06, 0.6, -0.3
# alpha, Cd, Cl, Cm: final Fluent monitor values
DATA = [(0, 0.42951, -0.00020, 0.000026), (2, 0.43411, 0.0820546, 0.037087), (4, 0.44582, 0.166676, 0.074707),
        (6, 0.46719, 0.257590, 0.113892), (8, 0.50075, 0.359820, 0.156229)]
FIRST6 = (6, 0.45960, 0.245339, 0.054346)   # upstream boundary still at 4 degrees
def derive(a, cd, cl, cm):
    r = math.radians(a); cn = cl*math.cos(r) + cd*math.sin(r); nan = float("nan")
    off = cm*LREF/cn if a else nan
    return dict(alpha=a, Cd=cd, Cl=cl, Cm=cm, CN=cn, CN_alpha_per_rad=cn/r if a else nan, CP_offset_m=off,
                x_cp_m=XREF+off, CP_pct_length_from_nose=-(XREF+off)/LBODY*100)
rows = [derive(*d) for d in DATA]; bad = derive(*FIRST6)
with open(ROOT/"results/missile_aoa_results_M2_mach2.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader()
    for r in rows: w.writerow({k: round(v, 5) if isinstance(v, float) else v for k, v in r.items()})
BLUE, ORANGE, INK, GREY = "#257de0", "#f47230", "#191919", "#666666"
def style(ax, x, y, title):
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=INK); ax.set_xlabel(x, color=GREY); ax.set_ylabel(y, color=GREY)
    ax.grid(color="#e6e6e6", lw=.8); ax.set_axisbelow(True); ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#bbbbbb"); ax.tick_params(colors=GREY)
fig, axs = plt.subplots(2, 2, figsize=(11, 8), dpi=150)
for ax, (k, yl, t) in zip(axs.flat, [("Cl", "Lift coefficient Cl", "Lift"), ("Cd", "Drag coefficient Cd", "Drag"),
        ("Cm", "Moment coefficient Cm (about x = −0.3 m)", "Pitching moment"),
        ("CP_pct_length_from_nose", "Centre of pressure (% of length from nose)", "Centre of pressure")]):
    p = [r for r in rows if r[k] == r[k]]
    ax.plot([r["alpha"] for r in p], [r[k] for r in p], color=BLUE, lw=2, marker="o", ms=7, mec="white", mew=1.5, zorder=3)
    ax.plot([6], [bad[k]], "o", ms=8, mfc="white", mec=ORANGE, mew=1.8, zorder=4)
    ax.annotate("6° setup error\n(upstream boundary at 4°)", (6, bad[k]), xytext=(4, -9), textcoords="offset points", color=GREY, fontsize=8.5, va="top")
    style(ax, "Angle of attack α (deg)", yl, t); ax.set_xticks([r["alpha"] for r in p])
axs[1, 1].set_ylim(45, 49)
fig.suptitle("Ogive-cylinder body at Mach 2, inviscid, M2 mesh", x=.01, ha="left", fontsize=12, color=INK)
fig.text(.01, .005, "Ansys Fluent 2026 R1 Student. Half model, reference area 1.414e-3 m², length 0.06 m. Hollow marker: first 6° run, not used in the results.", color=GREY, fontsize=8)
fig.tight_layout(rect=[0, .02, 1, .97]); fig.savefig(ROOT/"figures/missile_aoa_coefficients.png", facecolor="white")
def read(p):
    out = []
    for line in open(p, errors="replace"):
        q = line.split()
        if len(q) == 2 and q[0].isdigit(): out.append((int(q[0]), float(q[1])))
    return out
START = 2977
first = [(i-START, v) for i, v in read(ROOT/"data/monitors/m2_8deg_moment.out") if START <= i <= 3856]
fixed = [(i-START, v) for i, v in read(ROOT/"data/check_6deg/all_boundaries_6deg_moment.out") if i >= START]
fig, ax = plt.subplots(figsize=(10, 4.6), dpi=150)
for s, c, t in ((first, ORANGE, "Upstream boundary left at 4°"), (fixed, BLUE, "All three boundaries at 6°")):
    ax.plot(*zip(*s), color=c, lw=2); ax.annotate(f"{t}: Cm = {s[-1][1]:.3f}", s[-1], xytext=(-4, 8), textcoords="offset points", ha="right", fontsize=9.5, color=INK)
style(ax, "Iterations after leaving the converged 4° solution", "Moment coefficient Cm", "One missed boundary at 6° halved the pitching moment")
ax.set_ylim(0, .125); fig.tight_layout(); fig.savefig(ROOT/"figures/check_6deg_boundary.png", facecolor="white")
for r in rows + [bad]: print({k: round(v, 4) for k, v in r.items()})
print("check run last:", fixed[-1])
