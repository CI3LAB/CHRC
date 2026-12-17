"""Statistical figures reproducing Figure 4, Figure 6, and Supplementary Figure S1.

Run from the repository root:  python3 review/analysis/make_figures.py
Requires matplotlib. All values are computed from review/*.csv except the
per-year publication counts and the split of the mixed record basis, which are
the values reported in the manuscript (the coding table is per resource).

Outputs (vector PDF + 600 dpi PNG in review/analysis/figures/):
  figure4_corpus_circulation           Figure 4
  figure6_coverage_indicator           Figure 6
  figureS1_agreement_robustness        Supplementary Figure S1
"""
import csv, collections, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib import font_manager as fm

# ---------------------------------------------------------------- style
for f in ("Arial.ttf", "Arial Bold.ttf", "Arial Italic.ttf"):
    try: fm.fontManager.addfont("/System/Library/Fonts/Supplemental/" + f)
    except Exception: pass
plt.rcParams.update({
    "font.family": "Arial", "font.size": 8, "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.major.width": 0.8, "ytick.major.width": 0.8,
    "xtick.major.size": 3.5, "ytick.major.size": 3.5,
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
    "axes.axisbelow": True,
})
INK, MUTED, GRID = "#1A1A1A", "#5F6B70", "#E6E8E9"
SLATE, SLATE_LT, SLATE_MID, SLATE_DK, SLATE_XDK = "#78858B", "#B9C3C7", "#6F8C98", "#416D7C", "#1E4F5D"
TEAL, TEAL_LT, BLUE, BLUE_LT, ORANGE, RED = "#2F6F62", "#79A89C", "#4F7394", "#8FA9C1", "#C58A4A", "#B65046"
REF = {"H": "#397B6B", "R": "#3F6F9B", "T": "#BD7639", "E": "#845E7F"}
CMAP = LinearSegmentedColormap.from_list("cov", ["#F6F7F7", "#BDD7CF", "#397B6B"])

def panel(ax, letter, title, dx=-0.02):
    ax.text(dx, 1.06, letter, transform=ax.transAxes, fontsize=11, fontweight="bold",
            ha="right", va="bottom", color=INK)
    ax.text(dx + 0.03, 1.06, title, transform=ax.transAxes, fontsize=9, fontweight="bold",
            ha="left", va="bottom", color=INK)

def ftitle(fig, ax, letter, title, x):
    """Panel letter and title at a fixed figure x, just above the axes."""
    y = ax.get_position().y1 + 0.022
    fig.text(x, y, letter, fontsize=11, fontweight="bold", ha="left", va="bottom", color=INK)
    fig.text(x + 0.026, y, title, fontsize=9, fontweight="bold", ha="left", va="bottom", color=INK, linespacing=1.15)

def hgrid(ax, axis="x"):
    ax.grid(axis=axis, color=GRID, linewidth=0.7)
    ax.tick_params(colors=INK, labelsize=8)

OUT_DIR = "review/analysis/figures"

def save(fig, name):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, name)
    fig.savefig(path + ".pdf")
    fig.savefig(path + ".png", dpi=600)
    plt.close(fig)
    print("wrote", path)

# ---------------------------------------------------------------- data
R = "review/"
cons = list(csv.DictReader(open(R + "resources-coding.csv")))
coders = [list(csv.DictReader(open(R + f"independent-coding-coder{i}.csv"))) for i in range(1, 5)]
N = len(cons)
CAT = [c for c in cons[0] if c[:2] in ("H_", "R_", "T_", "E_")]
PROP = [c for c in cons[0] if c.startswith("I_")]
CAT_LABEL = {
    "H_capabilityAndRole": "H capability and role", "H_physicalState": "H physical state", "H_action": "H action",
    "H_intent": "H intent", "H_internalState": "H internal state",
    "R_capabilityAndConfiguration": "R capability and configuration", "R_physicalState": "R physical state",
    "R_action": "R action", "R_intent": "R intent",
    "T_specification": "T specification", "T_structure": "T structure", "T_allocation": "T allocation",
    "T_workObjectState": "T work-object state", "T_execution": "T execution",
    "E_geometricStructure": "E geometric structure", "E_semanticContent": "E semantic content",
    "E_operatingConditions": "E operating conditions"}
PROP_LABEL = {"I_modality": "Modality", "I_representationForm": "Representation form", "I_unitOfObservation": "Unit of observation",
              "I_measurementUnit": "Measurement unit", "I_source": "Source", "I_perspective": "Perspective",
              "I_encodingMethod": "Encoding method", "I_spatialReference": "Spatial reference", "I_temporalReference": "Temporal reference"}
cap = lambda r, c: r[c] == "captured"
rel = lambda r: [x for x in r["cross_referent_relations"].split(";") if x.strip() and x.strip() != "notReported"]
grp = lambda r, g: any(cap(r, c) for c in CAT if c[0] == g)
ngr = lambda r: sum(grp(r, g) for g in "HRTE")
sp = lambda r: r["I_spatialReference"] == "reported"
tp = lambda r: r["I_temporalReference"] == "reported"
pct = lambda n, d=N: 100.0 * n / d

def fleiss(col):
    n = 4; P = []; pj = collections.Counter()
    for i in range(N):
        cnt = collections.Counter(c[i][col] for c in coders)
        P.append((sum(v * v for v in cnt.values()) - n) / (n * (n - 1)))
        pj.update(cnt)
    Pb = sum(P) / N; Pe = sum((v / (N * n)) ** 2 for v in pj.values())
    return (Pb - Pe) / (1 - Pe)

# ================================================================ Figure 4
def figure4():
    fig = plt.figure(figsize=(7.6, 5.5))
    XL, XR = 0.012, 0.515                      # left edge of each column (panel letters)
    pos = {"a": [0.085, 0.605, 0.375, 0.315], "b": [0.700, 0.605, 0.255, 0.315],
           "c": [0.205, 0.095, 0.255, 0.315], "d": [0.645, 0.095, 0.310, 0.315]}

    # a: publications per year (values as reported in the manuscript; 172 publications)
    ax = fig.add_axes(pos["a"])
    years = list(range(2018, 2027)); n = [4, 9, 3, 10, 9, 15, 48, 50, 24]
    assert sum(n) == 172
    for y, v in zip(years, n):
        partial = y == 2026
        ax.bar(y, v, width=0.74, color="white" if partial else SLATE, edgecolor=SLATE,
               linewidth=1.0, hatch="///" if partial else None)
        ax.text(y, v + 0.9, str(v), ha="center", va="bottom", fontsize=8, color=INK)
    ax.set_xticks(years); ax.set_xticklabels(years, rotation=45, ha="right", rotation_mode="anchor")
    ax.set_ylabel("Included publications (n)"); ax.set_ylim(0, 54); hgrid(ax, "y")
    ax.text(2026, -13.5, "partial\nyear", ha="center", va="top", fontsize=6.5, color=MUTED, linespacing=0.95)
    ftitle(fig, ax, "a", "Publication growth accelerated after 2023", XL)

    # b: record basis (mixed split 37 + 5 as reported in the manuscript)
    ax = fig.add_axes(pos["b"])
    basis = collections.Counter(r["record_basis"] for r in cons)
    assert basis["mixed"] == 42
    rows = [("Episode only", basis["episode"], TEAL), ("Episode + elicited", 37, TEAL_LT),
            ("Model-generated only", basis["model-generated"], BLUE), ("Elicited only", basis["elicited"], ORANGE),
            ("Episode +\nmodel-generated", 5, BLUE_LT)]
    for i, (lab, v, col) in enumerate(rows):
        ax.barh(i, v, height=0.56, color=col)
        ax.text(v + 2, i, f"{v} ({pct(v):.1f}%)", va="center", fontsize=8, color=INK)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows]); ax.invert_yaxis()
    ax.set_xlim(0, 152); ax.set_xticks(range(0, 121, 40)); ax.set_xlabel("Consolidated resources (n)"); hgrid(ax)
    ftitle(fig, ax, "b", "Most resources contain records of an activity episode", XR)

    # c: access status as documented
    ax = fig.add_axes(pos["c"])
    acc = collections.Counter(r["access_status"] for r in cons)
    rows = [("Not reported", acc["not reported"], SLATE_LT),
            ("Available on request", acc["available on request"], SLATE),
            ("Metadata only", acc["metadata only"], SLATE),
            ("Restricted or unavailable", acc["restricted"] + acc["explicitly unavailable"], SLATE),
            ("Planned release", acc["planned release"], SLATE),
            ("Public files", acc["open public"], TEAL)]
    assert sum(v for _, v, _ in rows) == N
    for i, (lab, v, col) in enumerate(rows):
        ax.barh(i, pct(v), height=0.6, color=col)
        ax.text(pct(v) + 1.5, i, f"{v} ({pct(v):.1f}%)", va="center", fontsize=8, color=INK)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows]); ax.invert_yaxis()
    ax.get_yticklabels()[-1].set_fontweight("bold")
    ax.set_xlim(0, 100); ax.set_xticks(range(0, 101, 25)); ax.set_xlabel("Share of 170 resources (%)"); hgrid(ax)
    ax.text(0.99, 0.30, "Public files contain:\n1  recorded human-side data\n1  robot description files only\n0  paired human–robot records",
            transform=ax.transAxes, ha="right", va="center", fontsize=7.0, color=MUTED, linespacing=1.35)
    ftitle(fig, ax, "c", "Access is mostly undocumented; public files are rare", XL)

    # d: publications per resource within the corpus
    ax = fig.add_axes(pos["d"])
    link = collections.Counter(len(r["linked_publications"].split(";")) for r in cons)
    rows = [("One publication", link[1], SLATE), ("Two publications", link[2], TEAL_LT)]
    for i, (lab, v, col) in enumerate(rows):
        ax.barh(i, pct(v), height=0.42, color=col)
        ax.text(pct(v) + 1.5, i, f"{v} ({pct(v):.1f}%)", va="center", fontsize=8, color=INK)
    ax.set_yticks(range(2)); ax.set_yticklabels([r[0] for r in rows]); ax.invert_yaxis(); ax.set_ylim(1.75, -0.6)
    ax.set_xlim(0, 135); ax.set_xticks(range(0, 101, 25)); ax.set_xlabel("Share of 170 resources (%)"); hgrid(ax)
    ax.text(0.99, 0.15, "Counts publications in the corpus only;\nreuse outside it was not traced.",
            transform=ax.transAxes, ha="right", va="center", fontsize=7.0, color=MUTED, linespacing=1.35)
    ftitle(fig, ax, "d", "Few resources are linked to a second publication", XR)
    save(fig, "figure4_corpus_circulation")

# ================================================================ Figure 6
def category_axis(ax, labels=True):
    ax.set_yticks(range(len(CAT)))
    ax.set_yticklabels([CAT_LABEL[c] for c in CAT] if labels else [])
    if labels:
        for t, c in zip(ax.get_yticklabels(), CAT): t.set_color(REF[c[0]])
    ax.set_ylim(len(CAT) - 0.5, -0.5)

def figure6():
    fig = plt.figure(figsize=(7.6, 7.2))
    # a: coverage by record basis
    ax = fig.add_axes([0.228, 0.105, 0.305, 0.785])
    strata = [("Overall", cons)] + [(lab, [r for r in cons if r["record_basis"] == key]) for lab, key in
              [("Episode", "episode"), ("Mixed", "mixed"), ("Model", "model-generated"), ("Elicited", "elicited")]]
    M = [[pct(sum(cap(r, c) for r in rows), len(rows)) for _, rows in strata] for c in CAT]
    im = ax.imshow(M, cmap=CMAP, vmin=0, vmax=100, aspect="auto")
    for i, row in enumerate(M):
        for j, v in enumerate(row):
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=7.5, color="white" if v >= 62 else INK)
    category_axis(ax)
    ax.set_xticks(range(len(strata)))
    ax.set_xticklabels([f"{lab}\n(n={len(rows)})" for lab, rows in strata])
    ax.xaxis.tick_top(); ax.tick_params(axis="x", length=3.5, labelsize=7.2); ax.tick_params(axis="y", length=0, labelsize=8)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for k in (4.5, 8.5, 13.5): ax.axhline(k, color="white", linewidth=2.2)
    ax.axvline(0.5, color="white", linewidth=2.2)
    cax = ax.inset_axes([0.0, -0.055, 1.0, 0.012])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal"); cb.outline.set_linewidth(0.6)
    cb.set_label("Documented coverage within stratum (%)", fontsize=8); cb.ax.tick_params(labelsize=8, width=0.8, length=3)
    fig.text(0.012, 0.962, "a", fontsize=11, fontweight="bold", ha="left", va="bottom", color=INK)
    fig.text(0.038, 0.962, "Documented coverage varies by record basis", fontsize=9, fontweight="bold", ha="left", va="bottom", color=INK)

    # b: instantiation properties
    ax = fig.add_axes([0.765, 0.560, 0.175, 0.330])
    rows = sorted(((PROP_LABEL[p], sum(r[p] == "reported" for r in cons)) for p in PROP), key=lambda x: -x[1])
    for i, (lab, v) in enumerate(rows):
        ax.barh(i, pct(v), height=0.62, color=SLATE_MID)
        ax.text(pct(v) + 1.2, i, f"{v} ({pct(v):.1f}%)", va="center", fontsize=7.8, color=INK)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows]); ax.invert_yaxis()
    ax.set_xlim(0, 60); ax.set_xticks(range(0, 61, 20)); ax.set_xlabel("Resources reporting the property (%)"); hgrid(ax)
    ax.set_xlim(0, 78)
    fig.text(0.585, 0.962, "b", fontsize=11, fontweight="bold", ha="left", va="bottom", color=INK)
    fig.text(0.611, 0.962, "Instantiation properties are less visible", fontsize=9, fontweight="bold", ha="left", va="bottom", color=INK)

    # c: documentation indicator with its sensitivity to the conditions required
    ax = fig.add_axes([0.765, 0.105, 0.175, 0.330])
    c3 = [r for r in cons if ngr(r) >= 3]; c3r = [r for r in c3 if rel(r)]
    rows = [("Mapped resources", N, SLATE_LT, 0),
            ("≥ 3 referents covered", len(c3), SLATE_MID, 0),
            ("+ explicit relation", len(c3r), SLATE_DK, 0),
            ("+ spatial or temporal ref.", sum(sp(r) or tp(r) for r in c3r), SLATE_DK, 0),
            ("spatial reference", sum(sp(r) for r in c3r), "#8FA7B0", 1),
            ("temporal reference", sum(tp(r) for r in c3r), "#8FA7B0", 1),
            ("+ both references", sum(sp(r) and tp(r) for r in c3r), SLATE_XDK, 0)]
    assert [v for _, v, _, _ in rows] == [170, 147, 50, 26, 15, 14, 3]
    ypos = [0, 1, 2, 3, 3.78, 4.44, 5.4]
    for y, (lab, v, col, sub) in zip(ypos, rows):
        ax.barh(y, pct(v), height=0.40 if sub else 0.62, color=col)
        ax.text(pct(v) + 2, y, f"{v} ({pct(v):.1f}%)", va="center", fontsize=7.2 if sub else 7.8, color=MUTED if sub else INK)
    ax.set_yticks(ypos); ax.set_yticklabels([r[0] for r in rows]); ax.set_ylim(6.0, -0.55)
    for t, r in zip(ax.get_yticklabels(), rows):
        if r[3]: t.set_fontsize(7.2); t.set_color(MUTED); t.set_fontstyle("italic")
    ax.get_yticklabels()[-1].set_fontweight("bold")
    ax.set_xlim(0, 150); ax.set_xticks([0, 50, 100]); ax.set_xlabel("Share of 170 resources (%)"); hgrid(ax)
    both_all = sum(sp(r) and tp(r) for r in cons)
    assert both_all == 8   # stated in the caption
    fig.text(0.585, 0.468, "c", fontsize=11, fontweight="bold", ha="left", va="bottom", color=INK)
    fig.text(0.611, 0.468, "Relations and joint references are rare", fontsize=9, fontweight="bold", ha="left", va="bottom", color=INK)
    save(fig, "figure6_coverage_indicator")

# ================================================================ Supplementary Figure S1
def figureS1():
    kap = {c: fleiss(c) for c in CAT}
    cons_p = {c: pct(sum(cap(r, c) for r in cons)) for c in CAT}
    all4 = {c: pct(sum(all(cd[i][c] == "captured" for cd in coders) for i in range(N))) for c in CAT}
    any1 = {c: pct(sum(any(cd[i][c] == "captured" for cd in coders) for i in range(N))) for c in CAT}
    both = [r for r in cons if grp(r, "H") and grp(r, "R")]
    both_p = {c: pct(sum(cap(r, c) for r in both), len(both)) for c in CAT}
    y = range(len(CAT))

    fig = plt.figure(figsize=(7.6, 5.6))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.08, 1.08], left=0.268, right=0.978, top=0.845, bottom=0.105, wspace=0.17)

    def bands(ax):
        for k in (4.5, 8.5, 13.5): ax.axhline(k, color=GRID, linewidth=0.8)

    # a: agreement
    ax = fig.add_subplot(gs[0]); bands(ax)
    ax.axvspan(0.8, 1.0, color="#EEF2F1", zorder=0); ax.axvline(0.6, color=MUTED, linewidth=0.7, linestyle=(0, (3, 2)), zorder=1)
    ax.axvline(0.8, color=MUTED, linewidth=0.7, linestyle=(0, (3, 2)), zorder=1)
    for i, c in enumerate(CAT):
        ax.plot([0, kap[c]], [i, i], color=SLATE_LT, linewidth=1.4, zorder=2, solid_capstyle="round")
        ax.plot(kap[c], i, "o", ms=5.5, color=SLATE_DK, mec="white", mew=0.8, zorder=3)
        ax.text(kap[c] + 0.04, i, f"{kap[c]:.2f}", va="center", ha="left", fontsize=7, color=INK, zorder=5,
                bbox=dict(boxstyle="square,pad=0.12", fc="#EEF2F1" if kap[c] + 0.04 >= 0.8 else "white", ec="none"))
    category_axis(ax); ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, 1.16); ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0]); ax.set_xticklabels(["0", "0.2", "0.4", "0.6", "0.8", "1"])
    ax.set_xlabel("Fleiss' κ (four coders)"); ax.tick_params(labelsize=8)
    ax.text(0.9, -0.85, "κ > 0.8", ha="center", va="bottom", fontsize=6.8, color=MUTED)
    ax.text(0.0, 1.10, "a", transform=ax.transAxes, fontsize=11, fontweight="bold", ha="left", va="bottom")
    ax.text(0.10, 1.10, "Agreement by category", transform=ax.transAxes, fontsize=9, fontweight="bold", ha="left", va="bottom")

    # brackets linking the five pairs of categories the coders confused
    idx = {c: i for i, c in enumerate(CAT)}
    pairs = [("H_physicalState", "H_internalState", 1), ("H_action", "H_intent", 0), ("R_action", "R_intent", 0),
             ("T_specification", "T_execution", 0), ("E_geometricStructure", "E_operatingConditions", 0)]
    tr = ax.get_yaxis_transform()
    for a, b, lvl in pairs:
        x0 = -1.085 - 0.06 * lvl; x1 = x0 + 0.04
        ya, yb = idx[a], idx[b]
        ax.plot([x1, x0, x0, x1], [ya, ya, yb, yb], transform=tr, color=REF[a[0]], linewidth=0.9, clip_on=False, solid_capstyle="butt")
    ax.text(-1.16, -0.85, "pairs the coders\ndisagreed on", transform=tr, ha="left", va="bottom", fontsize=6.8, color=MUTED, linespacing=1.1, clip_on=False)

    # b: coverage under three coding rules
    ax = fig.add_subplot(gs[1]); bands(ax); hgrid(ax)
    for i, c in enumerate(CAT):
        ax.plot([all4[c], any1[c]], [i, i], color=SLATE_LT, linewidth=3.2, solid_capstyle="round", zorder=2)
        ax.plot(cons_p[c], i, "o", ms=5.5, color=SLATE_DK, mec="white", mew=0.8, zorder=3)
    category_axis(ax, labels=False); ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, 100); ax.set_xticks(range(0, 101, 25)); ax.set_xlabel("Resources coded as captured (%)")
    ax.text(0.0, 1.10, "b", transform=ax.transAxes, fontsize=11, fontweight="bold", ha="left", va="bottom")
    ax.text(0.10, 1.10, "Coverage by coding rule", transform=ax.transAxes, fontsize=9, fontweight="bold", ha="left", va="bottom")
    lx = 0.02
    ax.plot([lx, lx + 0.13], [1.062, 1.062], transform=ax.transAxes, color=SLATE_LT, linewidth=3.2, solid_capstyle="round", clip_on=False)
    ax.text(lx + 0.16, 1.062, "all four coders – any coder", transform=ax.transAxes, fontsize=6.8, va="center", color=MUTED)
    ax.plot(lx + 0.065, 1.022, "o", transform=ax.transAxes, ms=5, color=SLATE_DK, mec="white", mew=0.8, clip_on=False)
    ax.text(lx + 0.16, 1.022, "consensus (reported value)", transform=ax.transAxes, fontsize=6.8, va="center", color=MUTED)
    i = idx["H_intent"]
    ax.annotate(f"{all4['H_intent']:.1f}–{any1['H_intent']:.1f}%", xy=(any1["H_intent"], i), xytext=(any1["H_intent"] + 5, i),
                fontsize=7, va="center", color=INK)

    # c: all resources vs resources documenting both sides
    ax = fig.add_subplot(gs[2]); bands(ax); hgrid(ax)
    for i, c in enumerate(CAT):
        ax.plot([cons_p[c], both_p[c]], [i, i], color=SLATE_LT, linewidth=1.4, zorder=2)
        ax.plot(cons_p[c], i, "o", ms=5.5, mfc="white", mec=SLATE_DK, mew=1.1, zorder=3)
        ax.plot(both_p[c], i, "o", ms=5.5, color=TEAL, mec="white", mew=0.8, zorder=4)
    category_axis(ax, labels=False); ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, 100); ax.set_xticks(range(0, 101, 25)); ax.set_xlabel("Resources coded as captured (%)")
    ax.text(0.0, 1.10, "c", transform=ax.transAxes, fontsize=11, fontweight="bold", ha="left", va="bottom")
    ax.text(0.10, 1.10, "Coverage by subset", transform=ax.transAxes, fontsize=9, fontweight="bold", ha="left", va="bottom")
    ax.plot(lx + 0.065, 1.062, "o", transform=ax.transAxes, ms=5, mfc="white", mec=SLATE_DK, mew=1.1, clip_on=False)
    ax.text(lx + 0.16, 1.062, f"all resources (n = {N})", transform=ax.transAxes, fontsize=6.8, va="center", color=MUTED)
    ax.plot(lx + 0.065, 1.022, "o", transform=ax.transAxes, ms=5, color=TEAL, mec="white", mew=0.8, clip_on=False)
    ax.text(lx + 0.16, 1.022, f"both sides documented (n = {len(both)})", transform=ax.transAxes, fontsize=6.8, va="center", color=MUTED)
    save(fig, "figureS1_agreement_robustness")

if __name__ == "__main__":
    figure4(); figure6(); figureS1()
