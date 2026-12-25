"""Build docs/index.html and figures/contours_all_angles.png. Run plot_aoa_coefficients.py first."""
import base64, csv, io, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib
ROOT = Path(__file__).resolve().parents[1]
ANG = (0, 2, 4, 6, 8)
FONT = Path(matplotlib.get_data_path())/"fonts/ttf/DejaVuSans-Bold.ttf"
# x where the colour bar ends in each body picture, as a fraction of the width
LEGEND = {0: .13, 2: .12, 4: .12, 6: .255, 8: .193}
def field(a):
    """Crop every picture to the same physical window, so they line up."""
    im = Image.open(ROOT/f"contours/field_{a}deg.png").convert("RGB"); p = np.asarray(im); H, W, _ = p.shape
    w = p.min(2) > 250; w[:int(.17*H), int(.8*W):] = 0; w[int(.75*H):] = 0; w[:, :int(.2*W)] = 0
    ys = np.where(w.sum(1) > .35*W)[0]; cy = (ys[0]+ys[-1])/2; xs = np.where(w[int(cy)])[0]; s = (xs[-1]-xs[0])/.6
    box = (xs[-1]-.82*s, cy-.16*s, xs[-1]+.035*s, cy+.16*s)
    return im.resize((1400, 524), Image.LANCZOS, box=box)
def body(a):
    im = Image.open(ROOT/f"contours/body_{a}deg.png").convert("RGB"); W, H = im.size
    im = im.crop((int(LEGEND[a]*W), 0, int(.85*W), H)); p = np.asarray(im); m = p.min(2) < 247
    ys, xs = np.where(m); im = im.crop((xs.min(), ys.min(), xs.max()+1, ys.max()+1)); im.thumbnail((720, 480), Image.LANCZOS)
    out = Image.new("RGB", (760, 520), "white"); out.paste(im, ((760-im.width)//2, (520-im.height)//2)); return out
def uri(im, q=88):
    b = io.BytesIO(); im.save(b, "JPEG", quality=q, optimize=True); return "data:image/jpeg;base64,"+base64.b64encode(b.getvalue()).decode()
def png(name): return "data:image/png;base64,"+base64.b64encode((ROOT/"figures"/name).read_bytes()).decode()
def ramp():
    p = np.asarray(Image.open(ROOT/"contours/field_6deg.png").convert("RGB")).astype(int); x = int(.066*p.shape[1]); c = p[:, x]
    r = np.where((c[:, 0] > 180) & (c[:, 1] < 30) & (c[:, 2] < 30))[0][0]; b = np.where((c[:, 2] > 230) & (c[:, 0] < 20) & (c[:, 1] < 30))[0][-1]
    return ",".join("#%02x%02x%02x" % tuple(c[int(i)]) for i in np.linspace(b-3, r+3, 14))
F = {a: field(a) for a in ANG}
COLS = ramp().split(",")
sheet = Image.new("RGB", (1440, 3*330), "white"); d = ImageDraw.Draw(sheet); big, small = (ImageFont.truetype(str(FONT), k) for k in (24, 18))
for i, a in enumerate(ANG):
    x, y = (i % 2)*730, (i//2)*330; d.text((x+2, y+8), f"{a}°", font=big, fill="#191919"); sheet.paste(F[a].resize((710, 266), Image.LANCZOS), (x, y+44))
bar = Image.fromarray(np.uint8([[[int(c[j:j+2], 16) for j in (1, 3, 5)] for c in COLS]])).resize((600, 26), Image.BILINEAR)
sheet.paste(bar, (785, 820)); d.text((785, 780), "Static pressure", font=small, fill="#191919")
d.text((785, 854), "20 kPa", font=small, fill="#191919"); d.text((1385, 854), "300 kPa", font=small, fill="#191919", anchor="ra")
sheet.save(ROOT/"figures/contours_all_angles.png", optimize=True)
NOTE = {0: "The shock and wake are symmetric, so there is no lift.", 2: "The nose shock is already a little stronger underneath.",
        4: "The low-pressure region above the shoulder is growing.", 6: "This is the corrected run, with all three boundaries at 6°.",
        8: "The windward side of the nose is clearly loaded, and the wake has tilted."}
rows = list(csv.DictReader(open(ROOT/"results/missile_aoa_results_M2_mach2.csv")))
C, tab = [], ""
for r in rows:
    a = int(r["alpha"]); v = {k: float(r[k]) for k in r}; cp = v["CP_pct_length_from_nose"] if a else None
    C.append(dict(a=a, cl=v["Cl"], cd=v["Cd"], cm=v["Cm"], cp=cp, note=NOTE[a], f=uri(F[a]), b=uri(body(a))))
    x = [f"{v['Cd']:.5f}", f"{v['Cl']:.5f}".replace("-", "−"), f"{v['Cm']:.5f}"] + ([f"{v['CN']:.4f}", f"{v['CN_alpha_per_rad']:.2f}", f"{cp:.1f}"] if a else ["–"]*3)
    tab += f'<tr><th scope="row">{a}</th>' + "".join(f"<td>{q}</td>" for q in x) + "</tr>"
h = (ROOT/"scripts/report_template.html").read_text(encoding="utf-8")
for k, v in dict(RAMP=ramp(), TABLE=tab, DATA=json.dumps(C, ensure_ascii=False), CHECK=png("check_6deg_boundary.png"),
                 PICK="".join(f'<label><input type="radio" name="k" value="{a}" aria-label="{a} degrees"{" checked" if a == 6 else ""}><span>{a}°</span></label>' for a in ANG)).items():
    h = h.replace(f"@@{k}@@", v)
assert "@@" not in h
(ROOT/"docs/index.html").write_text(h, encoding="utf-8", newline="\n"); print("docs/index.html", len(h)//1024, "kB")
