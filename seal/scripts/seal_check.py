#!/usr/bin/env python3
"""Worst-case O-ring gland screen. Standard library only, Python 3.8+.

Method and limits: Parker O-Ring Handbook ORD 5700 (2007), printed pages in [].
Reads ../rings.csv and ../glands.csv. A screen, not a seal qualification.
Exit: 0 PASS, 1 FAIL, 2 bad or blocked input, 3 REVIEW or checks incomplete.
"""
import argparse
import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IN = 25.4
REF_C = 20.0
PSI_PER_BAR = 14.5038
CHART_SLACK = 4e-4  # in, 0.01 mm: drawing dimensions rounded to 2 decimals
# Table 2-5 [2-19], linear, per degF
RUBBER = {"nitrile": 6.2e-5, "neoprene": 7.6e-5, "fkm": 9.0e-5, "epdm": 8.9e-5,
          "silicone": 1.0e-4, "fluorosilicone": 1.5e-4}
HOUSING = {"aluminium": 1.3e-5, "stainless": 9.6e-6, "steel": 6.7e-6}
# Figure 3-2 [3-3], points read from the PDF's vector curves: (clearance in, psi)
EXTRUSION = {
    70: [(0, 3404), (.0029, 2161), (.0062, 1446), (.0099, 1026), (.0141, 775), (.0174, 611),
         (.0203, 453), (.0231, 317), (.0258, 219), (.0283, 149), (.0307, 100)],
    80: [(0, 6389), (.0023, 3778), (.0054, 2376), (.0091, 1604), (.0134, 1175), (.0191, 783),
         (.0241, 473), (.0271, 310), (.0293, 192), (.0318, 100)],
    90: [(0, 9986), (.0033, 5620), (.0071, 3359), (.0115, 2147), (.0165, 1478), (.0222, 851),
         (.0259, 523), (.0292, 310), (.032, 179), (.0344, 100)],
}
RADIAL = ("staticRadial", "recip", "rotary")
FACE = ("faceLiquid", "faceGas")


class InputError(Exception):
    pass


def span(text):
    """'1.27:1.37' or '1.3' -> (lo, hi). Colon, so negative values work."""
    try:
        v = [float(x) for x in text.split(":")]
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r}: use LOW:HIGH or one number")
    if len(v) not in (1, 2) or not all(map(math.isfinite, v)) or v[0] > v[-1]:
        raise argparse.ArgumentTypeError(f"{text!r}: use LOW:HIGH or one number")
    return v[0], v[-1]


def rows(name):
    with open(ROOT / name, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def load_ring(name, id_pm=None):
    r = next((r for r in rows("rings.csv") if r["ring"] == name), None)
    if not r:
        raise InputError(f"ring {name} is not in rings.csv (never interpolate a size)")
    if r["id_pm"] == "HOLD" and id_pm is None:
        raise InputError(f"{name}: handbook inch and metric ID tolerances conflict. "
                         "Get the supplier's tolerance and pass --id-pm")
    return (float(r["id_in"]), float(r["id_pm"]) if id_pm is None else id_pm,
            float(r["cs_in"]), float(r["cs_pm"]))


def load_gland(use, ring):
    n = int(ring.split("-")[1])
    g = next((g for g in rows("glands.csv")
              if g["use"] == use and int(g["first"]) <= n <= int(g["last"])), None)
    if not g:
        raise InputError(f"no {use} chart row covers {ring}")
    return g


def mil(text):
    a, _, b = text.partition("-")
    return float(a) / 1000, float(b or a) / 1000


def section_loss(x):
    """% loss of compression diameter at x % ID stretch, Figure 3-3 [3-8]."""
    if x <= 0:
        return 0.0
    if x > 25:
        raise InputError(f"stretch {x:.1f}% is beyond Figure 3-3 (25%)")
    if x <= 3:
        return max(0.0, -.005 + 1.19*x - .19*x**2 - .001*x**3 + .008*x**4)
    return .56 + .59*x - .0046*x**2


def loss_range(lo, hi):
    pts = [lo, hi] + ([3.0, 3.0 + 1e-9] if lo <= 3 < hi else [])  # the two fits step at 3 %
    y = [section_loss(p) for p in pts]
    return min(y), max(y)


def max_clearance(psi, shore, low_strength):
    """Largest clearance (in) Figure 3-2 allows; None if hardness is off the chart."""
    key = max((k for k in EXTRUSION if k <= shore), default=None)
    if key is None:
        return None
    pts, p = EXTRUSION[key], max(psi, 100.0)  # chart floor is 100 psi
    if p >= pts[0][1]:
        return 0.0
    for (c0, p0), (c1, p1) in zip(pts, pts[1:]):
        if p >= p1:
            c = c0 + (c1 - c0) * math.log(p0 / p) / math.log(p0 / p1)
            break
    return c * (.4 if low_strength else 1)


def squeeze(L, w):
    return 100 * (1 - L / w)


def evaluate(a):
    """Return (header, checks, needs). a: parsed args, lengths already in inches."""
    ring_id, id_pm, cs, cs_pm = load_ring(a.ring, a.id_pm)
    g = load_gland(a.use, a.ring)
    head = [f"{a.ring}: ID {ring_id*IN:.3f} +/-{id_pm*IN:.3f}, CS {cs*IN:.3f} +/-{cs_pm*IN:.3f} mm"
            f" | {a.use}, chart {g['chart']}"]
    checks, needs = [], []

    def add(status, name, value, limit):
        checks.append((status, name, value, limit))

    if a.use == "boss":
        needs.append("port standard, thread and fitting drawing (boss glands are not calculated)")
        return head, checks, needs

    chart_L = mil(g["L"])
    L = a.L or chart_L
    head.append(f"gland depth L {L[0]*IN:.3f}-{L[1]*IN:.3f} mm" + ("" if a.L else " [chart value, ASSUMED]"))
    if L[0] <= 0:
        raise InputError("gland depth must be positive")
    inside = chart_L[0] - CHART_SLACK <= L[0] and L[1] <= chart_L[1] + CHART_SLACK
    add("PASS" if inside else "REVIEW", "depth vs chart", f"{L[0]*IN:.3f}-{L[1]*IN:.3f} mm",
        f"{chart_L[0]*IN:.3f}-{chart_L[1]*IN:.3f} mm")
    if a.use == "crush":
        needs.append("triangular cavity volume from the section drawing, chart 4-6 (squeeze/fill not calculated)")
        return head, checks, needs

    chart_G = mil(g["G"])
    G = a.G or chart_G
    head[-1] += f", width G {G[0]*IN:.3f}-{G[1]*IN:.3f} mm" + ("" if a.G else " [chart value, ASSUMED]")
    R = a.R if a.R is not None else mil(g["R"])[1]
    if a.R is None:
        head[-1] += f", corner R {R*IN:.2f} mm [chart max, ASSUMED]"
    if G[0] <= a.backup_width:
        raise InputError("groove width must exceed the backup width")
    if not a.backup_width:
        inside = chart_G[0] - CHART_SLACK <= G[0] and G[1] <= chart_G[1] + CHART_SLACK
        add("PASS" if inside else "REVIEW", "width vs chart", f"{G[0]*IN:.3f}-{G[1]*IN:.3f} mm",
            f"{chart_G[0]*IN:.3f}-{chart_G[1]*IN:.3f} mm")

    # Stretch. id_x: % on ring ID, mid_x: fraction on the section centreline (for volume).
    id_x, mid_x = (0.0, 0.0), 0.0
    if a.seat and a.seat_od:
        raise InputError("give --seat or --seat-od, not both")
    if a.seat_od:
        if a.use not in FACE:
            raise InputError("--seat-od is for internal-pressure face seals")
        od = ring_id + 2*cs
        tol = min(.01*od, .060)
        ok = od - tol - 1e-6 <= a.seat_od[0] and a.seat_od[1] <= od + 1e-6
        add("PASS" if ok else "REVIEW", "groove OD fit", f"{a.seat_od[0]*IN:.2f}-{a.seat_od[1]*IN:.2f} mm",
            f"{(od-tol)*IN:.2f}-{od*IN:.2f} mm [4-18]")
        mid_x = (a.seat_od[0] - (od + id_pm + 2*cs_pm)) / (ring_id + cs)
    elif a.seat:
        if a.seat[0] <= 0:
            raise InputError("seat diameter must be positive")
        id_x = (100*(a.seat[0]/(ring_id + id_pm) - 1), 100*(a.seat[1]/(ring_id - id_pm) - 1))
        mid_x = (a.seat[0] - ring_id - id_pm) / (ring_id + cs)
        txt = f"{id_x[0]:.2f} to {id_x[1]:.2f} %"
        if a.use == "rotary":
            add("REVIEW" if id_x[1] > 0 else "PASS", "ID stretch", txt, "none on a rotating shaft [2-19]")
        else:
            add("FAIL" if id_x[0] > 5 else "REVIEW" if id_x[1] > 5 or id_x[0] < -1 else "PASS",
                "ID stretch", txt, "<= 5 % [3-9]; loose beyond -1 % flagged (tool's own limit)")
        if a.use in FACE:
            tol = min(.01*ring_id, .060)
            ok = ring_id - 1e-6 <= a.seat[0] and a.seat[1] <= ring_id + tol + 1e-6
            add("PASS" if ok else "REVIEW", "groove ID fit", f"{a.seat[0]*IN:.2f}-{a.seat[1]*IN:.2f} mm",
                f"{ring_id*IN:.2f}-{(ring_id+tol)*IN:.2f} mm [4-18]")
    else:
        needs.append("seat diameter: --seat (surface the ring ID sits on) or --seat-od (face, internal pressure)")
    loss = loss_range(*id_x)

    # Temperature and swell: volume change dV. Section follows sqrt(1+dV) with the ID held [3-9].
    ar = ah = 0.0
    temps = [REF_C]
    if a.temp and a.material and a.housing:
        ar, ah = RUBBER[a.material]*1.8, HOUSING[a.housing]*1.8
        temps += list(a.temp)
    else:
        needs.append("temperature effects: --temp, --material and --housing")
    swell = a.swell or (0.0, 0.0)
    if not a.swell:
        needs.append("fluid volume swell range in %: --swell (supplier data)")
    if swell[0] <= -50:
        raise InputError("swell must be above -50 %")
    lo, hi, fill = [], [], []
    area_free = math.pi/4 * (cs + cs_pm)**2 / (1 + mid_x)
    corners = 2*(1 - math.pi/4)*R**2
    nominal = []
    for t in temps:
        th, hs = 3*ar*(t - REF_C), 1 + ah*(t - REF_C)
        v0, v1 = 1 + th + swell[0]/100, 1 + th + swell[1]/100
        w0 = (cs - cs_pm)*(1 - loss[1]/100)*math.sqrt(v0)
        w1 = (cs + cs_pm)*(1 - loss[0]/100)*math.sqrt(v1)
        shallow, deep = (L[0] - a.offset)*hs, (L[1] + a.offset)*hs
        if shallow <= 0:
            raise InputError("offset leaves no gland depth")
        lo.append((squeeze(deep, w0), w0 - deep, t))
        hi.append((squeeze(shallow, w1), t))
        room = L[0]*(G[0] - a.backup_width) - corners
        mid = sum(L)/2*(sum(G)/2 - a.backup_width) - corners
        if min(room, mid) <= 0:
            raise InputError("corner radius leaves no gland area")
        fill.append((100*area_free*v1/(room*hs**2), t))
        nominal.append(100*math.pi/4*cs**2*v1/(mid*hs**2))
    s_lo, s_hi, f_hi, f_nom = min(lo), max(hi), max(fill), max(nominal)

    if a.use == "rotary":
        add("PASS" if s_lo[0] >= 0 else "REVIEW", "min squeeze", f"{s_lo[0]:.1f} % at {s_lo[2]:g} C",
            ">= 0 % [5-39]")
    else:
        add("PASS" if s_lo[1] >= .007 else "FAIL", "min squeeze",
            f"{s_lo[0]:.1f} %, {s_lo[1]*IN:.3f} mm at {s_lo[2]:g} C", ">= 0.178 mm (.007 in) [3-9]")
    text_max = {"recip": 16.0, "rotary": 0.0}.get(a.use, 30.0)
    limit = max(text_max, squeeze(chart_L[0], cs + cs_pm))  # Parker's own charts run slightly past the text
    add("PASS" if s_hi[0] <= limit + .05 else "REVIEW", "max squeeze",
        f"{s_hi[0]:.1f} % at {s_hi[1]:g} C", f"<= {limit:.1f} % [3-9, chart {g['chart']}]")
    if a.use in RADIAL and not a.offset:
        needs.append("radial offset between parts (side load): --offset; squeeze above assumes concentric")

    add("FAIL" if f_nom > 90 or f_hi[0] > 100 else "PASS" if f_hi[0] <= 85 else "REVIEW", "max gland fill",
        f"{f_hi[0]:.1f} % at {f_hi[1]:g} C (nominal size {f_nom:.1f} %)",
        "<= 85 % target; fails > 90 % nominal or > 100 % worst [3-9]")

    if a.pressure is None or a.gap is None or a.hardness is None:
        needs.append("extrusion: --pressure (max incl. test/transient), --gap (max, loaded) and --hardness")
    else:
        psi = a.pressure*PSI_PER_BAR
        allow = max_clearance(psi, a.hardness, a.material in ("silicone", "fluorosilicone"))
        if allow is None:
            add("REVIEW", "extrusion gap", f"{a.gap*IN:.3f} mm", "hardness below Figure 3-2 (70 Shore A)")
        else:
            hot = bool(a.temp and a.temp[1] > 71)
            add("FAIL" if a.gap > allow else "REVIEW" if hot else "PASS", "extrusion gap",
                f"{a.gap*IN:.3f} mm at {a.pressure:g} bar",
                f"<= {allow*IN:.3f} mm, no safety factor [3-3]" + ("; chart valid to 71 C" if hot else ""))
        if a.use == "rotary" and psi > 800:
            add("REVIEW", "rotary pressure", f"{psi:.0f} psi", "<= 800 psi [5-39]")
    if not a.material:
        needs.append("material: --material (compatibility, and silicone's 60 % clearance cut)")
    if a.use == "rotary":
        if a.rpm is None or not a.seat:
            needs.append("surface speed: --rpm and --seat (shaft diameter)")
        else:
            fpm = math.pi*a.seat[1]*a.rpm/12
            top = float(g["max_fpm"])
            add("FAIL" if fpm > top else "PASS" if fpm >= 200 else "REVIEW", "surface speed",
                f"{fpm:.0f} ft/min", f"200-{top:.0f} [5-39]; below 200 use recip")
    return head, checks, needs


def verdict(checks, needs):
    s = {c[0] for c in checks}
    return "FAIL" if "FAIL" in s else "REVIEW" if "REVIEW" in s or needs else "PASS"


def parser():
    p = argparse.ArgumentParser(description="Worst-case O-ring gland screen (Parker ORD 5700, 2007). "
                                "Ranges are LOW:HIGH. For a negative range write --swell=-2:5")
    p.add_argument("--selftest", action="store_true", help="check the maths against Parker's printed charts")
    p.add_argument("--use", choices=FACE + RADIAL + ("crush", "boss"))
    p.add_argument("--ring", help="dash size, e.g. 2-041")
    p.add_argument("--units", choices=("mm", "in"), default="mm", help="all lengths below (default mm)")
    p.add_argument("--L", type=span, help="assembled gland depth, including any face gap")
    p.add_argument("--G", type=span, help="groove width")
    p.add_argument("--R", type=float, help="max groove corner radius")
    p.add_argument("--seat", type=span, help="diameter the ring ID sits on (non-round groove: perimeter/pi)")
    p.add_argument("--seat-od", type=span, help="groove OD, face seal with internal pressure")
    p.add_argument("--gap", type=float, help="max loaded extrusion gap: diametral if radial, face gap if flange")
    p.add_argument("--offset", type=float, default=0.0, help="max radial offset of the mating parts")
    p.add_argument("--backup-width", type=float, default=0.0, help="total backup ring width in the groove")
    p.add_argument("--id-pm", type=float, help="supplier ID tolerance, replaces the table's")
    p.add_argument("--pressure", type=float, help="max differential, bar")
    p.add_argument("--hardness", type=float, help="Shore A")
    p.add_argument("--material", choices=sorted(RUBBER))
    p.add_argument("--housing", choices=sorted(HOUSING))
    p.add_argument("--temp", type=span, help="seal temperature range, C")
    p.add_argument("--swell", type=span, help="volume swell range, %%")
    p.add_argument("--rpm", type=float)
    return p


def parse(argv=None):
    p = parser()
    a = p.parse_args(argv)
    if a.selftest:
        return a
    if not a.use or not a.ring:
        p.error("--use and --ring are required")
    for k in ("R", "gap", "offset", "backup_width", "id_pm", "pressure", "hardness", "rpm"):
        v = getattr(a, k)
        if v is not None and not (math.isfinite(v) and v >= 0):
            p.error(f"--{k.replace('_', '-')} must be zero or more")
    if a.offset and a.use not in RADIAL:
        p.error("--offset is only for radial glands")
    k = 1/IN if a.units == "mm" else 1.0
    for n in ("L", "G", "seat", "seat_od"):
        v = getattr(a, n)
        setattr(a, n, v and (v[0]*k, v[1]*k))
    for n in ("R", "gap", "offset", "backup_width", "id_pm"):
        v = getattr(a, n)
        setattr(a, n, None if v is None else v*k)
    return a


def selftest():
    # Printed squeeze % (min, max) from charts 4-2 [4-9], 4-3 [4-18], 5-2a [5-30]
    printed = {("staticRadial", "2-010"): (22, 32), ("staticRadial", "2-110"): (17, 24),
               ("staticRadial", "2-210"): (16, 23), ("staticRadial", "2-325"): (15, 21),
               ("staticRadial", "2-430"): (15, 20), ("faceLiquid", "2-010"): (19, 32),
               ("faceLiquid", "2-110"): (20, 30), ("faceLiquid", "2-210"): (20, 30),
               ("faceLiquid", "2-325"): (21, 30), ("faceLiquid", "2-430"): (21, 29),
               ("recip", "2-010"): (15, 25), ("recip", "2-110"): (10, 17),
               ("recip", "2-210"): (9, 16), ("recip", "2-325"): (8, 14), ("recip", "2-430"): (11, 16)}
    for (use, ring), want in printed.items():
        _, _, cs, pm = load_ring(ring)
        L = mil(load_gland(use, ring)["L"])
        got = squeeze(L[1], cs - pm), squeeze(L[0], cs + pm)
        assert all(abs(x - y) <= 1.01 for x, y in zip(got, want)), (use, ring, got, want)

    def run(text):
        h, c, n = evaluate(parse(text.split()))
        return verdict(c, n), {x[1]: x for x in c}, n
    full = ("--ring 2-210 --use staticRadial --seat 18.8:18.9 --pressure 10 --gap 0.1 --hardness 70 "
            "--material nitrile --housing aluminium --temp 5:40 --swell 0:5 --offset 0.02")
    v, c, n = run(full)
    assert v == "PASS" and not n, (v, c, n)
    assert run(full + " --gap 2")[1]["extrusion gap"][0] == "FAIL"
    assert run(full + " --L 3.5:3.6")[1]["min squeeze"][0] == "FAIL"
    assert run(full + " --G 3.2:3.3")[1]["max gland fill"][0] == "FAIL"
    assert run(full + " --seat 20:20.1")[1]["ID stretch"][0] == "FAIL"
    assert run("--ring 2-210 --use staticRadial")[0] == "REVIEW"  # missing inputs never PASS
    assert abs(section_loss(5) - 3.395) < 1e-9
    assert abs(max_clearance(1000, 70, False) - .0103) < .0005     # Figure 3-2, by eye .010
    assert abs(max_clearance(1000, 70, True)/max_clearance(1000, 70, False) - .4) < 1e-9
    mm, inch = run(full)[1], run("--units in --ring 2-210 --use staticRadial --seat 0.740157:0.744094 --offset "
                                 "0.00078740 --temp 5:40 --material nitrile --housing aluminium --swell 0:5")[1]
    assert mm["ID stretch"] == inch["ID stretch"] and mm["max squeeze"] == inch["max squeeze"]
    try:
        load_ring("2-201")
        raise AssertionError("HOLD ring was accepted")
    except InputError:
        pass
    print(f"selftest OK: {len(printed)} Parker chart rows reproduced within 1 point of squeeze")


def main(argv=None):
    a = parse(argv)
    try:
        if a.selftest:
            selftest()
            return 0
        head, checks, needs = evaluate(a)
    except (InputError, OSError) as e:
        print(f"BLOCKED: {e}", file=sys.stderr)
        return 2
    print("\n".join(head))
    for s, name, value, limit in checks:
        print(f"{s:7}{name}: {value} (limit {limit})")
    for n in needs:
        print(f"NEED   {n}")
    v = verdict(checks, needs)
    print(f"RESULT {v}. Not covered: chemical compatibility, compression set, finish, housing strength. "
          "Confirm with a leak test.")
    return {"PASS": 0, "FAIL": 1, "REVIEW": 3}[v]


if __name__ == "__main__":
    sys.exit(main())
