"""Static pressure on the symmetry plane, drawn from Fluent .cas.h5/.dat.h5 files.
Usage: python scripts/plot_pressure_field.py out.png "title" case.cas.h5 ["title2" case2.cas.h5]
Needs h5py. The Fluent files are not in the repo because of their size."""
import sys
import h5py, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
def load(case):
    with h5py.File(case) as c, h5py.File(case.replace(".cas.", ".dat.")) as d:
        f = c["meshes/1/faces"]; z = f["zoneTopology"]
        names = z["name"][()].flat[0].decode().split(";"); i = names.index("symmetry")
        a, b = int(z["minId"][i]), int(z["maxId"][i])
        off = np.r_[0, np.cumsum(f["nodes/1/nnodes"][()])]; nd = f["nodes/1/nodes"][()]
        xyz = c["meshes/1/nodes/coords/1"][()]
        polys = [xyz[nd[off[k-1]:off[k]] - 1][:, :2] for k in range(a, b+1)]
        g = d["results/1/phase-1/faces/SV_P/1"]; lo = int(np.ravel(g.attrs["minId"])[0])
        return polys, g[()][a-lo:b-lo+1] / 1000   # gauge = absolute offset checked in caption
out, rest = sys.argv[1], sys.argv[2:]
pairs = list(zip(rest[::2], rest[1::2])); n = len(pairs)
fig, axs = plt.subplots(n, 1, figsize=(10, 4.6*n + .5), squeeze=False)
for ax, (t, case) in zip(axs.flat, pairs):
    P, p = load(case)
    pc = PolyCollection([np.c_[-q[:, 0], q[:, 1]] for q in P], array=p, cmap="viridis", edgecolors="face", linewidths=.2); pc.set_clim(30, 260)
    ax.add_collection(pc); ax.set(xlim=(-.15, 1.0), ylim=(-.25, .25), aspect="equal", ylabel="y (m)")
    ax.set_title(t, loc="left", fontsize=11.5, fontweight="bold"); ax.spines[["top", "right"]].set_visible(False)
    print(t, "p range kPa", p.min().round(1), p.max().round(1), "upstream median", np.median([v for q, v in zip(P, p) if q[:, 0].mean() > .15]).round(1))
axs[-1, 0].set_xlabel("Distance from nose (m). Flow is left to right, tilted upwards")
fig.colorbar(pc, ax=axs, shrink=.8/n+.25, pad=.02).set_label("Static pressure (kPa)")
fig.savefig(out, dpi=160, bbox_inches="tight", facecolor="white")
