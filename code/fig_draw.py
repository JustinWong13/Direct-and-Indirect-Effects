#%% Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.ticker import MultipleLocator, NullLocator, FormatStrFormatter

base_path = Path.cwd() / "data"
# Or enter your folder path here
#base_path = Path(r".\data")

#%%Fig1 b-i
dfA = pd.read_excel(base_path / "fig1A_scientists.xlsx")
dfB = pd.read_excel(base_path / "fig1B_pivot_migrants.xlsx")
pivot_dict = (dfB.set_index(["domain_pair", "Year"])["pivot_scientists_count"].to_dict())
pairs = [
    ("Phase transition", "Complex networks"),
    ("Ribosome structure", "RNA sequencing"),
    ("Quantum devices", "Quantum computing"),
    ("Carbon nanotubes", "Graphene")
]
x_positions = [2005, 2005, 2005, 2011]
year_ranges = [(1990, 2020), (1990, 2020), (1990, 2020), (2000, 2020)]
old_color = "#BE6681"
new_color = "#698ABB"
migration_color = "#698ABB"
left_axis_color = "black"
dpi = 600
figsize = (24, 11.5)
fontsize_set = 24
top_y_config = {0: ((0.0, 1.2), [0.0, 0.5, 1.0]), 1: ((0.0, 1.5), [0.0, 0.5, 1.0, 1.5]), 
                2: ((0.0, 1.2), [0.0, 0.5, 1.0]), 3: ((0.0, 3.2), [0.0, 1.0, 2.0, 3.0]),}
bottom_y_config = {0: ((0, 2), [0, 1, 2]), 1: ((0, 6), [0, 3, 6]), 
                   2: ((0, 2), [0, 1, 2]), 3: ((0, 2), [0, 1, 2]),}
plt.rcParams["xtick.color"] = "black"
plt.rcParams["ytick.color"] = "black"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
fig, axes = plt.subplots(2, 4, figsize=figsize, dpi=dpi)
axes = np.atleast_2d(axes)
def set_x_axis(ax, col, year_min, year_max):
    if col != 3:
        ax.set_xlim(year_min - 1, year_max + 1)
    else:
        ax.set_xlim(year_min - 0.5, year_max + 1)
    ax.xaxis.set_major_locator(MultipleLocator(10 if col in (0, 1, 2) else 5))
def style_axis(ax, ylabel):
    ax.set_facecolor("none")
    ax.grid(False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(True)
    ax.spines["bottom"].set_visible(True)
    for side in ["left", "bottom"]:
        ax.spines[side].set_color("black")
        ax.spines[side].set_linewidth(1)
    ax.tick_params(axis="both", which="major", bottom=True, top=False,left=True, right=False, direction="out", length=10, width=1, pad=5, labelsize=fontsize_set)
    ax.set_ylabel(ylabel, fontsize=fontsize_set, color="black", labelpad=6)
    ax.set_xlabel("Year", fontsize=fontsize_set, color=left_axis_color, labelpad=6)
    ax.yaxis.set_minor_locator(NullLocator())
def add_transition_window(ax, years, x_position):
    y_max_val = ax.get_ylim()[1]
    for start, end in [(x_position - 5, x_position), (x_position, x_position + 5)]:
        mask = (years >= start) & (years <= end)
        ax.fill_between(years[mask], 0, y_max_val, color="gray", alpha=0.2, zorder=-2, edgecolor="none")
    ax.plot([x_position, x_position], [0, y_max_val], color="gray", linestyle="-", linewidth=2, zorder=-1)
def add_unit_text(ax, text):
    ax.text(0.05, 1.01, text, ha="center", va="bottom", fontsize=fontsize_set - 2, color=left_axis_color, transform=ax.transAxes)
def domain_pair_key(old_field, new_field):
    return f"{old_field.replace(' ', '_')}_{new_field.replace(' ', '_')}"
for col, ((old_field, new_field), x_position, (year_min, year_max)) in enumerate(zip(pairs, x_positions, year_ranges)):
    data_old = (dfA[dfA["field"] == old_field][["Year", "scientists_count"]].rename(columns={"scientists_count": "old_count"}))
    data_new = (dfA[dfA["field"] == new_field][["Year", "scientists_count"]].rename(columns={"scientists_count": "new_count"}))
    if data_old.empty or data_new.empty:
        print(f"[warn] Missing data for {old_field} / {new_field}")
        continue
    merged = (pd.merge(data_old, data_new, on="Year", how="inner").sort_values("Year"))
    merged = merged[(merged["Year"] >= year_min) & (merged["Year"] <= year_max)]
    years = merged["Year"].to_numpy()
    y_old = merged["old_count"].to_numpy() / 1e4
    y_new = merged["new_count"].to_numpy() / 1e4
    dp_key = domain_pair_key(old_field, new_field)
    mig_s = np.array([pivot_dict.get((dp_key, y), 0) for y in years], dtype=float)
    
    ax0 = axes[0, col]
    ax0.plot(years, y_old, "-o", ms=8, linewidth=2, color=old_color, label=old_field)
    ax0.plot(years, y_new, "-o", ms=8, linewidth=2, color=new_color, label=new_field)
    ax0.set_ylim(*top_y_config[col][0])
    ax0.set_yticks(top_y_config[col][1])
    if col == 3:
        ax0.yaxis.set_major_formatter(FormatStrFormatter("%.1f"))
    set_x_axis(ax0, col, year_min, year_max)
    add_transition_window(ax0, years, x_position)
    add_unit_text(ax0, r"$\times 10^4$")
    style_axis(ax0, "Scientists")
    
    ax1 = axes[1, col]
    if col != 3:
        mig_show = mig_s / 1e2
        unit_text = r"$\times 10^2$"
    else:
        mig_show = mig_s / 1e3
        unit_text = r"$\times 10^3$"
    ax1.bar(years, mig_show, width=0.85, color=migration_color, alpha=0.7, edgecolor=migration_color, linewidth=0.3, zorder=0)
    ax1.set_ylim(*bottom_y_config[col][0])
    ax1.set_yticks(bottom_y_config[col][1])
    ax1.yaxis.set_major_formatter(FormatStrFormatter("%.1f"))
    set_x_axis(ax1, col, year_min, year_max)
    add_transition_window(ax1, years, x_position)
    add_unit_text(ax1, unit_text)
    style_axis(ax1, "Pivot scientists")
plt.tight_layout(h_pad=1.5, w_pad=4)
plt.show()
#%% Fig2 b
df = pd.read_excel(base_path / "fig2_2nd_order_dis.xlsx")
config = [('old', df.iloc[:2], 'fig1_C.svg'),('new', df.iloc[2:], 'fig1_D.svg')]
for domain, data, filename in config:
    fig, ax = plt.subplots(figsize=(3.5, 3.5), dpi=300)
    ax.pie(
        data['size'].tolist(),
        colors=data['color'].tolist(),
        startangle=90, counterclock=False,
        pctdistance=0.78,
        wedgeprops={'width': 0.42, 'edgecolor': 'white'})
    plt.tight_layout()
    plt.show()
#%% Fig2 c-n
import re
import matplotlib.ticker as ticker
from matplotlib.ticker import FixedLocator, FixedFormatter
dfA = pd.read_excel(base_path / "fig2_pivot_probability_with_established_neighbors.xlsx")
dfB = pd.read_excel(base_path / "fig2_pivot_probability_with_emerging_neighbors.xlsx")
dfC = pd.read_excel(base_path / "fig2_regression_coefficients.xlsx")
prob1_color = '#BE6681'; prob1b_color = '#BE6681'; prob2_color = '#698ABB'; prob2b_color = '#698ABB'
def ensure_stderr(df):
    if "stderr" not in df.columns:
        if "ci95" in df.columns:
            df["stderr"] = df["ci95"] / 1.96
        else:
            raise ValueError("DataFrame must contain either 'stderr' or 'ci95'.")
    return df
dfA = ensure_stderr(dfA)
dfB = ensure_stderr(dfB)
dfC = ensure_stderr(dfC)
field_pairs = ["Phase Transition_Complex Networks", "Ribosome Structure_RNA Sequencing", "Quantum Devices_Quantum Computing", "Carbon Nanotubes_Graphene"]
field_pairs = [fp for fp in field_pairs if fp in dfA["field_pair"].unique()]
def bin_sort_key(x):
    s = str(x).strip()
    s = s.replace("—", "–").replace("-", "–")
    first = s.split("–")[0]
    nums = re.findall(r"\d+", first)
    if len(nums) == 0:
        return np.inf
    return int(nums[0])
def sort_bin_df(d):
    return (
        d.copy()
        .assign(_bin_order=lambda x: x["bin"].map(bin_sort_key))
        .sort_values("_bin_order")
        .drop(columns="_bin_order")
    )
def style_prob_axis(ax, ylabel):
    ax.set_ylabel(ylabel, fontsize=fontsize_set, labelpad=10)
    ax.set_xlabel("Neighbors", fontsize=fontsize_set, labelpad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(False)
    ax.spines["left"].set_visible(True)
    ax.yaxis.set_ticks_position("left")
    ax.yaxis.set_label_position("left")
    ax.spines["bottom"].set_color("black")
    ax.spines["left"].set_color("black")
    ax.tick_params(axis="both", which="major", left=True, right=False, direction="out", length=10, width=1, pad=5, labelsize=fontsize_set)
    ax.spines["top"].set_linewidth(1)
    ax.spines["right"].set_linewidth(1)
    ax.spines["left"].set_linewidth(1)
    ax.spines["bottom"].set_linewidth(1)
def style_coef_axis(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(True)
    ax.spines["bottom"].set_color("black")
    ax.spines["left"].set_color("black")
    ax.tick_params(axis="both", which="major", left=True, right=False, direction="out", length=10, width=1, pad=5, labelsize=fontsize_set)
    ax.spines["top"].set_linewidth(1)
    ax.spines["right"].set_linewidth(1)
    ax.spines["left"].set_linewidth(1)
    ax.spines["bottom"].set_linewidth(1)
    ax.grid(False)
def sig_label(pval):
    if pval < 0.01:
        return "***"
    elif pval < 0.05:
        return "**"
    elif pval < 0.1:
        return "*"
    return ""
figsize = (24, 16.5)
dpi = 600
fontsize_set = 24
errorbar_set = 2
fig, axes = plt.subplots(3, len(field_pairs), figsize=figsize, dpi=dpi)
plt.subplots_adjust(wspace=0.28, hspace=0.25)
for col, field_pair in enumerate(field_pairs):
    ax = axes[0, col]
    dfa = dfA[dfA["field_pair"] == field_pair].copy()
    dfa_2 = sort_bin_df(dfa[dfa["type"] == "2-order"])
    dfa_1 = sort_bin_df(dfa[dfa["type"] == "1-order"])
    labels1 = dfa_2["bin"].tolist()
    labels1b = dfa_1["bin"].tolist()
    p1_new = 1 - dfa_2["pivot_probability"].to_numpy()
    se1_new = dfa_2["stderr"].to_numpy()
    p1b_new = 1 - dfa_1["pivot_probability"].to_numpy()
    se1b_new = dfa_1["stderr"].to_numpy()
    x1 = np.arange(len(labels1))
    x1b = np.arange(len(labels1b))
    ax.errorbar( x1, p1_new, yerr=se1_new, fmt="--o", color=prob1_color, elinewidth=errorbar_set, linewidth=3, capsize=0, markersize=12, zorder=4)
    ax.errorbar( x1b, p1b_new, yerr=se1b_new, fmt="-o", color=prob1b_color, elinewidth=errorbar_set, linewidth=3, capsize=0, markersize=12, zorder=4)
    ax.set_xticks(x1)
    ax.set_xticklabels(labels1, fontsize=fontsize_set)
    if col in [0, 1, 2]:
        ax.set_ylim(0.6, 1.0)
        ax.set_yticks([0.6, 0.7, 0.8, 0.9, 1.0])
    else:
        ax.set_ylim(0.2, 0.6)
        ax.set_yticks([0.2, 0.3, 0.4, 0.5, 0.6])
    nA = max(len(labels1), len(labels1b))
    ax.set_xlim(-0.4, nA - 1 + 0.3)
    style_prob_axis(ax, "1 - pivot probability")
    ax = axes[1, col]
    dfb = dfB[dfB["field_pair"] == field_pair].copy()
    dfb_1 = sort_bin_df(dfb[dfb["type"] == "1-order"])
    dfb_2 = sort_bin_df(dfb[dfb["type"] == "2-order"])
    labels2 = dfb_1["bin"].tolist()
    labels2b = dfb_2["bin"].tolist()
    p2 = dfb_1["pivot_probability"].to_numpy()
    se2 = dfb_1["stderr"].to_numpy()
    p2b = dfb_2["pivot_probability"].to_numpy()
    se2b = dfb_2["stderr"].to_numpy()
    x2 = np.arange(len(labels2))
    x2b = np.arange(len(labels2b))
    ax.errorbar(x2, p2, yerr=se2, fmt="-o", color=prob2_color, elinewidth=errorbar_set, linewidth=3, capsize=0, markersize=12, zorder=4)
    ax.errorbar(x2b, p2b, yerr=se2b, fmt="--o", color=prob2b_color, elinewidth=errorbar_set, linewidth=3, capsize=0, markersize=12, zorder=4)
    ax.set_xticks(x2)
    ax.set_xticklabels(labels2, fontsize=fontsize_set)
    if col in [0, 1, 2]:
        ax.set_ylim(0.0, 0.60)
        ax.set_yticks([0, 0.2, 0.4, 0.6])
    elif col == 3:
        ax.set_ylim(0.20, 0.8)
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, _: "{:.1f}".format(y)))
    ax.yaxis.set_minor_locator(NullLocator())
    nB = max(len(labels2), len(labels2b))
    ax.set_xlim(-0.4, nB - 1 + 0.3)
    style_prob_axis(ax, "Pivot probability")
    ax = axes[2, col]
    dfc = dfC[dfC["field_pair"] == field_pair].copy()
    coef_order = { ("emerging", "2-order"): 0, ("emerging", "1-order"): 1, ("established", "2-order"): 2, ("established", "1-order"): 3}
    dfc["_order"] = dfc.apply( lambda r: coef_order[(r["neighbor_field"], r["type"])], axis=1)
    dfc = dfc.sort_values("_order")
    ypos = np.array([0, 1, 2, 3])
    labels_B = ["2-order", "1-order", "2-order", "1-order"]
    ax.yaxis.set_major_locator(FixedLocator(ypos))
    ax.yaxis.set_major_formatter(FixedFormatter(labels_B))
    colors_C = ["#698ABB", "#698ABB", "#BE6681", "#BE6681"]
    for i, (_, row) in enumerate(dfc.iterrows()):
        coef = row["coef"]
        se = row["stderr"]
        if np.isnan(coef) or np.isnan(se):
            print(f"Skipping index {i} due to NaN value.")
            continue
        if se < 0:
            se = abs(se)
        ax.errorbar(coef, ypos[i], xerr=se, fmt="o", linestyle="", mfc=colors_C[i], mec=colors_C[i],
            ecolor=colors_C[i], elinewidth=errorbar_set, capsize=0, markersize=12,zorder=5)
    ax.tick_params(axis="y", which="major", left=False, labelleft=False, pad=6)
    ax.axvline( 0, color="black", linestyle="--", lw=1, dashes=(10, 5))
    if col == 2:
        ax.set_xlim(-1.5, 1.5)
    elif col == 3:
        ax.set_xlim(-1.5, 1.5)
        ax.set_xticks([-1, 0, 1])
    elif col == 0:
        ax.set_xlim(-1.5, 1.5)
    else:
        ax.set_xlim(-1.5, 1.5)
        ax.set_xticks([-1, 0, 1])
    ax.set_ylim(-0.5, 3.5)
    ax.set_xlabel("Reg. coeffi.", fontsize=fontsize_set, labelpad=10)
    style_coef_axis(ax)
    for i, (_, row) in enumerate(dfc.iterrows()):
        coef = row["coef"]
        pval = row["pval"]
        sig = sig_label(pval)
        ax.text(coef, ypos[i] + 0.00, sig, va="bottom", ha="center", fontsize=fontsize_set - 2, color="black")
plt.tight_layout(h_pad=3.0, w_pad=5.0)
for ax in axes.flatten():
    ax.grid(False)
plt.show()

#%% Fig2 o-r
df = pd.read_excel(base_path /"fig2_reg_coef_dis.xlsx")
required_columns = {"field_pair", "neighbor_type", "coef", "stderr", "pval"}
missing_columns = required_columns.difference(df.columns)
for column in ["coef", "stderr", "pval"]:
    df[column] = pd.to_numeric(df[column], errors="raise")
neighbor_order = ["Established 2-Nbr", "Established 1-Nbr", "Emerging 1-Nbr", "Emerging 2-Nbr"]
color_map = {"Established 1-Nbr": "#BE6681", "Established 2-Nbr": "#BE6681", "Emerging 1-Nbr": "#698ABB", "Emerging 2-Nbr": "#698ABB"}
xlim_map = {"Established 1-Nbr": (-1.5, 1.5), "Established 2-Nbr": (-1.5, 1.5), "Emerging 1-Nbr": (-1.9, 1.9), "Emerging 2-Nbr": (-1.5, 1.5)}
def sig_ratio_text(tmp, threshold=0.05):
    ratio = (tmp["pval"] < threshold).mean()
    return f"Sig.% = {ratio:.1%}"
def setup_ax(ax, label, fontsize=24):
    ax.axvline(0, color="black", linestyle="--", linewidth=1, dashes=(8, 4), zorder=1)
    ax.set_xlim(*xlim_map[label])
    ax.set_yticks([])
    ax.tick_params(axis="x", labelsize=fontsize + 4, direction="out", length=6, width=1)
    ax.tick_params(axis="y", left=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_linewidth(1)
    ax.grid(False)
    ax.set_xlabel("Reg. coeffi.", fontsize=fontsize + 4, labelpad=6)
fontsize_set = 22
dpi = 600
np.random.seed(42)
fig, axes = plt.subplots(1, 4, figsize=(24, 6), dpi=dpi)
for ax, label in zip(axes, neighbor_order):
    tmp = df[df["neighbor_type"] == label].reset_index(drop=True)
    y = np.random.uniform(-0.28, 0.28, len(tmp))
    ax.scatter(tmp["coef"], y, s=80, color=color_map[label], alpha=0.8, zorder=3)
    ax.axvline(0, color="black", linestyle="--", linewidth=1, dashes=(10, 5), zorder=1)
    mean_coef = tmp["coef"].mean()
    stats_text = f"Mean = {mean_coef:.3f}\n{sig_ratio_text(tmp)}"
    ax.text(0.03, 0.95, stats_text, transform=ax.transAxes, ha="left", va="top", multialignment="left", fontsize=fontsize_set, linespacing=1.5)
    ax.set_xlim(*xlim_map[label])
    for spine in ["top", "right", "left", "bottom"]:
        ax.spines[spine].set_linewidth(1)
        ax.spines[spine].set_color("black")
    ax.tick_params(axis="both", which="major", left=True, right=False, direction="out", length=10, width=1, pad=5, labelsize=fontsize_set + 4)
    setup_ax(ax, label)
    ax.set_ylim(-0.40, 0.5)
    ax.set_yticks([])
plt.tight_layout(w_pad=7)
plt.show()
#%% Fig3 a-p
from matplotlib.patches import Patch
df_row1 = pd.read_excel(base_path / "fig3_radar_of_established_neighbors.xlsx")
df_row2 = pd.read_excel(base_path / "fig3_radar_of_emerging_neighbors.xlsx")
df_row3 = pd.read_excel(base_path / "fig3_coauthored_hit_papers.xlsx")
df_row4 = pd.read_excel(base_path / "fig3_citing_of_neighbors.xlsx")
fontsize_set, errorbar_set = 24, 2
figsize, dpi = (24, 20), 300
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
plt.rcParams["xtick.color"] = "black"
plt.rcParams["ytick.color"] = "black"
field_pairs = ["Phase Transition_Complex Networks", "Ribosome Structure_RNA Sequencing", "Quantum Devices_Quantum Computing", "Carbon Nanotubes_Graphene"]
field_pairs = [fp for fp in field_pairs if fp in set(df_row1["field_pair"])]
metric_names = ["Papers", "Hit papers", "C10 citations", "H-index", "Seniority", "Team size"]
metric_codes = [chr(65 + i) for i in range(len(metric_names))]
fig, axes = plt.subplots(4, 4, figsize=figsize, dpi=dpi)
plt.subplots_adjust(wspace=0.0, hspace=0.0)
def nudge(ax, dx=0.0, dy=0.0):
    pos = ax.get_position()
    ax.set_position([pos.x0 + dx, pos.y0 + dy, pos.width, pos.height])
def shift_row(fig, row_index, dy):
    for ax in fig.axes:
        if getattr(ax, "get_subplotspec", None) is None:
            continue
        ss = ax.get_subplotspec()
        if ss.get_gridspec().nrows == 4 and ss.rowspan.start == row_index:
            nudge(ax, dy=dy)
def style_cartesian_axis(ax):
    ax.grid(False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(True)
    for side in ["top", "right", "left", "bottom"]:
        ax.spines[side].set_linewidth(1)
    ax.spines["bottom"].set_color("black")
    ax.spines["left"].set_color("black")
    ax.tick_params(axis="both", which="major", left=True, right=False, direction="out", length=10, width=1, pad=5, labelsize=fontsize_set)
def radar_values(df, field_pair, neighbor_field, neighbor_type):
    sub = df[(df["field_pair"] == field_pair) & (df["neighbor_field"] == neighbor_field) & (df["type"] == neighbor_type)].set_index("metric")
    return sub.reindex(metric_names)["relative_ratio"].to_numpy(dtype=float)
def draw_manual_radar_grid(ax, angles):
    theta_grid = np.linspace(0, 2 * np.pi, 200)
    for r, lw, dash in [(0, 1.5, [2, 1]), (60, 1.5, [7.5, 3.8]), (120, 3, [4, 2])]:
        line, = ax.plot(theta_grid, np.full_like(theta_grid, r), color="gray", linewidth=lw, alpha=0.7, zorder=1)
        line.set_dashes(dash)
    for angle in angles:
        line, = ax.plot([angle, angle], [0, 120], color="gray", linewidth=1.5, alpha=0.7, zorder=1)
        line.set_dashes([8, 4])
def setup_radar_axis(ax, angles):
    ax.set_theta_zero_location("W")
    ax.set_theta_direction(-1)
    ax.spines["polar"].set_visible(False)
    ax.set_ylim(0, 120)
    ax.set_yticks([0, 60, 120])
    ax.set_yticklabels([])
    ax.tick_params(axis="y", labelsize=fontsize_set, labelleft=True, pad=20)
    ax.grid(False)
    draw_manual_radar_grid(ax, angles)
    ax.set_xticks(angles)
    ax.set_xticklabels([])
def draw_radar(ax, df, field_pair, neighbor_field, color):
    angles = np.linspace(0, 2 * np.pi, len(metric_names), endpoint=False)
    for vals, ls, zo in [(radar_values(df, field_pair, neighbor_field, "2-order"), "--", 7), (radar_values(df, field_pair, neighbor_field, "1-order"), "-", 5)]:
        ax.plot(np.r_[angles, angles[0]], np.r_[vals, vals[0]], linewidth=3, color=color, marker="o", markersize=12, zorder=zo, linestyle=ls)
    for angle, label, r in zip(angles, metric_codes, [130, 130, 130, 130, 132, 132]):
        ax.text(angle, r, label, ha="center", va="center", fontsize=fontsize_set, color="black", fontname="Arial")
    setup_radar_axis(ax, angles)
def get_bar_value(df, field_pair, neighbor_field, neighbor_type, measure):
    row = df[(df["field_pair"] == field_pair) & (df["neighbor_field"] == neighbor_field) & (df["type"] == neighbor_type) & (df["measure"] == measure)]
    return (np.nan, 0) if row.empty else (row["percentage"].iloc[0], row["stderr"].iloc[0])
def get_citing_value(df, field_pair, neighbor_field, neighbor_type):
    row = df[(df["field_pair"] == field_pair) & (df["neighbor_field"] == neighbor_field) & (df["type"] == neighbor_type)]
    return (np.nan, 0) if row.empty else (row["citing_probability"].iloc[0], row["stderr"].iloc[0])
for col, field_pair in enumerate(field_pairs):
    ax = axes[0, col]
    ax.remove()
    ax = fig.add_subplot(4, 4, col + 1, projection="polar")
    draw_radar(ax, df_row1, field_pair, "established", "#BE6681")
    ax = axes[1, col]
    ax.remove()
    ax = fig.add_subplot(4, 4, 4 + col + 1, projection="polar")
    draw_radar(ax, df_row2, field_pair, "emerging", "#698ABB")
    ax1 = axes[2, col]
    coauth_color, hit_color = "#A4AECB", "#F8CEC8"
    group_order = [("established", "1-order"), ("established", "2-order"), ("emerging", "1-order"), ("emerging", "2-order")]
    coauth_vals, coauth_se = zip(*[get_bar_value(df_row3, field_pair, nf, nt, "Coauthored") for nf, nt in group_order])
    hit_vals, hit_se = zip(*[get_bar_value(df_row3, field_pair, nf, nt, "Hit papers") for nf, nt in group_order])
    x, width = np.arange(4), 0.40
    left_x, right_x = x - width / 2, x + width / 2
    ax1.bar(left_x, coauth_vals, width, color=[coauth_color] * 4, edgecolor="none", alpha=1.0)
    ax1.bar(right_x, hit_vals, width, color=[hit_color] * 4, edgecolor="none", alpha=1.0)
    for i in range(4):
        ax1.errorbar(left_x[i], coauth_vals[i], yerr=coauth_se[i], fmt="none", ecolor=coauth_color, elinewidth=errorbar_set, capsize=8, capthick=errorbar_set)
        ax1.errorbar(right_x[i], hit_vals[i], yerr=hit_se[i], fmt="none", ecolor=hit_color, elinewidth=errorbar_set, capsize=8, capthick=errorbar_set)
    ax1.set_xticks(x)
    ax1.set_xticklabels(["", "", "", ""], fontsize=fontsize_set, fontname="Arial")
    ax1.set_ylabel("Percentage (%)", fontsize=fontsize_set, fontname="Arial", labelpad=16)
    ax1.set_ylim(0, 80 if col in [2, 3] else 60)
    ax1.set_yticks([0, 20, 40, 60, 80] if col in [2, 3] else [0, 20, 40, 60])
    if col == 0:
        ax1.legend(handles=[Patch(facecolor=coauth_color, edgecolor="none", label="Coauthored"), Patch(facecolor=hit_color, edgecolor="none", label="Hit papers")], loc="upper left", bbox_to_anchor=(0.33, 1.06), frameon=False, fontsize=fontsize_set, ncol=1, handlelength=2, handleheight=0.6, handletextpad=0.4, columnspacing=0.2, labelspacing=0.2, borderpad=0.2)
    style_cartesian_axis(ax1)
    ax0 = axes[3, col]
    citing_order = [("established", "2-order"), ("emerging", "1-order"), ("emerging", "2-order")]
    ratios, ses = zip(*[get_citing_value(df_row4, field_pair, nf, nt) for nf, nt in citing_order])
    x, colors = [0.5, 0.7, 0.9], ["#BE6681", "#698ABB", "#698ABB"]
    ax0.bar(x, ratios, color=colors, alpha=1, width=0.1, edgecolor="none")
    for xi, ratio, se, color in zip(x, ratios, ses, colors):
        ax0.plot([xi, xi], [ratio, ratio + se], color=color, linewidth=errorbar_set, zorder=5)
        ax0.plot([xi - 0.015, xi + 0.015], [ratio + se, ratio + se], color=color, linewidth=errorbar_set, solid_capstyle="butt", zorder=5)
    ax0.set_xticks(x)
    ax0.set_xticklabels(["", "", ""], fontsize=fontsize_set, fontname="Arial")
    ax0.set_ylim(0, 0.8)
    ax0.set_xlim(0.4, 1.0)
    ax0.set_yticks([0, 0.2, 0.4, 0.6, 0.8])
    ax0.set_yticklabels(["0", "0.2", "0.4", "0.6", "0.8"], fontsize=fontsize_set)
    ax0.set_ylabel("Citing probability", fontsize=fontsize_set, fontname="Arial", labelpad=8)
    style_cartesian_axis(ax0)
plt.tight_layout(h_pad=4, w_pad=5)
fig.canvas.draw()
shift_row(fig, row_index=3, dy=-0.04)
plt.show()
#%% Fig4 a-p
from matplotlib.ticker import FormatStrFormatter

df_row1 = pd.read_excel(base_path / "fig4_papers_year_stay_pivot.xlsx")
df_row2 = pd.read_excel(base_path / "fig4_hitpapers_year_stay_pivot.xlsx")
df_row3 = pd.read_excel(base_path / "fig4_papers_ate.xlsx")
df_row4 = pd.read_excel(base_path / "fig4_hit_papers_ate.xlsx")
switch_color = '#698ABB'   # Pivot
stay_color = '#BE6681'     # Stay
field_pairs = ["Phase Transition_Complex Networks", "Ribosome Structure_RNA Sequencing", "Quantum Devices_Quantum Computing", "Carbon Nanotubes_Graphene"]
field_pairs = [fp for fp in field_pairs if fp in set(df_row1["field_pair"].dropna().unique())]
fig, axes = plt.subplots(4, 4, figsize=(24, 22))
def style_axis(ax):
    ax.grid(False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color("black")
    ax.spines["left"].set_color("black")
    ax.spines["left"].set_linewidth(1)
    ax.spines["bottom"].set_linewidth(1)
    ax.tick_params(axis="both", which="major", left=True, right=False, bottom=True, top=False, direction="out", length=10, width=1, pad=5, labelsize=fontsize_set)
def add_legend(ax):
    ax.legend(loc="upper left", bbox_to_anchor=(-0.03, 1.07), fontsize=fontsize_set, frameon=False, handlelength=1.5, handletextpad=0.3, markerfirst=True, numpoints=1, markerscale=1)
def plot_ts(ax, df, fp, ylabel, ylim, yticks, legend=False):
    sub = df[df["field_pair"] == fp].copy()
    if sub.empty:
        ax.axis("off")
        return
    select_year = int(sub["select_year"].iloc[0])
    for group, color, label, zline, zerr in [("stay", stay_color, "Stay", 6, 5), ("pivot", switch_color, "Pivot", 3, 5)]:
        d = sub[sub["group"] == group].sort_values("year")
        ax.plot(d["year"], d["mean"], linestyle="-", marker="o", markersize=12, linewidth=3, color=color, alpha=1.0, label=label, zorder=zline)
        ax.errorbar(d["year"], d["mean"], yerr=d["stderr"], fmt="none", ecolor=color, elinewidth=2, capsize=0, alpha=1.0, zorder=zerr)
    ax.axvline(x=select_year, color="gray", linestyle="-", linewidth=2, zorder=-1)
    ax.set_ylabel(ylabel, fontsize=fontsize_set, labelpad=8)
    ax.set_xlabel("Year", fontsize=fontsize_set, labelpad=8)
    ax.set_ylim(*ylim)
    ax.set_yticks(yticks)
    ax.yaxis.set_major_formatter(FormatStrFormatter("%.1f"))
    ax.set_xticks([select_year - 5, select_year, select_year + 5])
    style_axis(ax)
    if legend:
        add_legend(ax)
def sig_star(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else "ns"
def plot_sig_bar(ax, x1, x2, y_line, tick_length, star_offset, p):
    ax.plot([x1, x2], [y_line, y_line], color="black", lw=1.5, solid_capstyle="projecting")
    ax.plot([x1, x1], [y_line, y_line - tick_length], color="black", lw=1.5, solid_capstyle="projecting")
    ax.plot([x2, x2], [y_line, y_line - tick_length], color="black", lw=1.5, solid_capstyle="projecting")
    ax.text((x1 + x2) / 2, y_line + star_offset, sig_star(p), ha="center", va="bottom", fontsize=fontsize_set - 2, fontweight="bold")
def plot_ate(ax, df, fp, ylabel, ylim, yticks, line_offset, tick_length, star_offset):
    sub = df[df["field_pair"] == fp].copy()
    if sub.empty:
        ax.axis("off")
        return
    group_order, x_pos, bar_width, colors = ["overall", "low", "high"], [0.2, 0.55, 0.8], 0.18, ["#B5AED5", "#BE6681", "#698ABB"]
    vals, ses, pvals = [], [], []
    for g in group_order:
        row = sub[sub["group"] == g]
        vals.append(np.nan if row.empty else row["cate"].iloc[0])
        ses.append(np.nan if row.empty else row["stderr"].iloc[0])
        pvals.append(np.nan if row.empty else row["p_value"].iloc[0])
    for x, val, se, color in zip(x_pos, vals, ses, colors):
        if not np.isnan(val):
            ax.bar(x, val, width=bar_width, color=color, edgecolor="none", linewidth=0, yerr=se, error_kw={"elinewidth": 2, "ecolor": color, "capsize": 8, "capthick": 2, "alpha": 1.0})
    p_diff_s = sub["low_vs_high_p_value"].dropna()
    p_diff = p_diff_s.iloc[0] if len(p_diff_s) else np.nan
    if not np.isnan(p_diff) and not np.isnan(vals[1]) and not np.isnan(vals[2]) and not np.isnan(ses[1]) and not np.isnan(ses[2]):
        y_line, x1, x2 = max(vals[1] + ses[1], vals[2] + ses[2]) + line_offset, x_pos[1], x_pos[2]
        if y_line > ax.get_ylim()[1]:
            ax.set_ylim(ax.get_ylim()[0], y_line + 0.01)
        plot_sig_bar(ax, x1, x2, y_line, tick_length, star_offset, p_diff)
    ax.set_xlim(0, 1)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(["", "", ""], fontsize=fontsize_set - 2, rotation=0)
    ax.tick_params(axis="x", which="both", length=0)
    ax.set_ylabel(ylabel, fontsize=fontsize_set, labelpad=8)
    ax.set_ylim(*ylim)
    ax.set_yticks(yticks)
    if max(yticks) >= 1:
        ax.yaxis.set_major_formatter(FormatStrFormatter("%.1f"))
    style_axis(ax)
ts_rows = [(0, df_row1, "Papers", (0, 3.2), [0, 1.0, 2.0, 3.0]), (1, df_row2, "Hit papers", (0, 0.45), [0, 0.2, 0.4])]
ate_rows = [(2, df_row3, "ATE (papers)", (0, 2.0), [0, 1.0, 2.0], 0.14, 0.035, -0.03), (3, df_row4, "ATE (hit papers)", (0, 0.22), [0, 0.1, 0.2], 0.015, 0.0035, -0.0034)]
for r, df, ylabel, ylim, yticks in ts_rows:
    for c, fp in enumerate(field_pairs):
        plot_ts(axes[r, c], df, fp, ylabel, ylim, yticks, legend=(c == 0))
for r, df, ylabel, ylim, yticks, line_offset, tick_length, star_offset in ate_rows:
    for c, fp in enumerate(field_pairs):
        plot_ate(axes[r, c], df, fp, ylabel, ylim, yticks, line_offset, tick_length, star_offset)
for r in range(4):
    for c in range(len(field_pairs), 4):
        axes[r, c].axis("off")
plt.tight_layout(h_pad=1, w_pad=2)
plt.show()
#%% Fig 5 a-l
dfA = pd.read_excel(base_path / "fig5_pivot_probability_group.xlsx")
dfB = pd.read_excel(base_path / "fig5_ate_hit_papers_group.xlsx")
dfC = pd.read_excel(base_path / "fig5_zero_split_radar_plot_data.xlsx")
if "stderr_lower" not in dfA.columns and {"pivot_probability", "ci_lower", "ci_upper"}.issubset(dfA.columns):
    dfA["stderr_lower"] = (dfA["pivot_probability"] - dfA["ci_lower"]) / 1.96
    dfA["stderr_upper"] = (dfA["ci_upper"] - dfA["pivot_probability"]) / 1.96
if "stderr" not in dfB.columns and "se" in dfB.columns:
    dfB["stderr"] = dfB["se"]
domain_pairs = ["Phase Transition_Complex Networks", "Ribosome Structure_RNA Sequencing", "Quantum Devices_Quantum Computing", "Carbon Nanotubes_Graphene"]
#domain_pairs = [x for x in domain_pairs if x in set(dfA["field_pair"].dropna())]
domain_pairs = [x for x in domain_pairs if x in set(dfA["field_pair"].dropna()) and x in set(dfC["field_pair"].dropna())]
variables = ["Papers", "H-index", "Seniority"]
feature_display = {"1st-order neighbors (emerging)": "1st", "H-index": "H-index", "Seniority": "Seniority"}
fontsize_set, errorbar_set = 24, 2
top_color = globals().get("color_map", {}).get("High-impact Scientist", "#698ABB")
other_color = globals().get("color_map", {}).get("Regular Scientist", "#BE6681")
group_colors = {"LRHG": "#4CA4D0", "HRLG": "#ED746B"}
fig = plt.figure(figsize=(24, 15))
fig.subplots_adjust(wspace=0.3, hspace=0.2)
def style_axis(ax, xsize=None, ysize=None, xpad=5):
    ax.grid(False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color("black")
    ax.spines["left"].set_color("black")
    ax.spines["left"].set_linewidth(1)
    ax.spines["bottom"].set_linewidth(1)
    ax.tick_params(axis="y", which="major", left=True, right=False, direction="out", length=10, width=1, pad=5, labelsize=fontsize_set if ysize is None else ysize)
    ax.tick_params(axis="x", which="major", bottom=True, top=False, direction="out", length=10, width=1, pad=xpad, labelsize=fontsize_set - 2 if xsize is None else xsize)
def sig_text(p, ns="ns"):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ns
def sig_bar(ax, x1, x2, y, tick, text_offset, text, italic=False):
    ax.plot([x1, x2], [y, y], color="black", linewidth=1.5, solid_capstyle="projecting", zorder=5)
    ax.plot([x1, x1], [y - tick, y], color="black", linewidth=1.5, solid_capstyle="projecting", zorder=5)
    ax.plot([x2, x2], [y - tick, y], color="black", linewidth=1.5, solid_capstyle="projecting", zorder=5)
    ax.text((x1 + x2) / 2, y + text_offset, text, ha="center", va="bottom", fontsize=fontsize_set - 4, color="black", style="italic" if italic else "normal")
def draw_two_group_bar(ax, vals_top, vals_other, err_top, err_other, pvals, ylabel, ylim, yticks, col_idx, legend=False, mode="prob"):
    x = np.arange(len(variables))
    w = 0.35
    ax.bar(x - w / 2, vals_top, width=w, color=top_color, label="Top 10%", edgecolor="none", linewidth=3 if mode == "prob" else 0, yerr=err_top, error_kw={"elinewidth": errorbar_set, "capsize": 8, "capthick": errorbar_set, "ecolor": top_color, "alpha": 1.0})
    ax.bar(x + w / 2, vals_other, width=w, color=other_color, label="Others", edgecolor="none", linewidth=3 if mode == "prob" else 0, yerr=err_other, error_kw={"elinewidth": errorbar_set, "capsize": 8, "capthick": errorbar_set, "ecolor": other_color, "alpha": 1.0})
    if mode == "prob":
        yr = ylim[1] - ylim[0]
        line_offset, tick_length, text_offset = (yr * 0.060, yr * 0.015, yr * -0.018) if col_idx == 3 else (yr * 0.065, yr * 0.015, yr * -0.018)
        tops = np.nanmax(np.vstack([np.asarray(vals_top) + np.asarray(err_top)[1], np.asarray(vals_other) + np.asarray(err_other)[1]]), axis=0)
        bracket_shrink = w * 0.12
        for i, p in enumerate(pvals):
            if not np.isnan(p):
                sig_bar(ax, x[i] - w / 2 + bracket_shrink, x[i] + w / 2 - bracket_shrink, tops[i] + line_offset, tick_length, text_offset, sig_text(p))
    else:
        line_offset, tick_length = 0.085, 0.020
        tops = np.nanmax(np.vstack([np.asarray(vals_top) + np.asarray(err_top), np.asarray(vals_other) + np.asarray(err_other)]), axis=0)
        if np.nanmax(tops + line_offset) > ax.get_ylim()[1]:
            ax.set_ylim(ax.get_ylim()[0], np.nanmax(tops + line_offset) + 0.01)
        for i, p in enumerate(pvals):
            if not np.isnan(p):
                sig = sig_text(p, "n.s.")
                sig_bar(ax, x[i] - w / 2 - w * 0.025, x[i] + w / 2 + w * 0.025 + 0.005, tops[i] + line_offset, tick_length, 0.01 if sig == "n.s." else -0.02, sig, italic=(sig == "n.s."))
    ax.set_ylabel(ylabel, fontsize=fontsize_set, labelpad=10)
    ax.set_xlim(-0.5, len(variables) - 0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(variables, rotation=0, ha="center")
    ax.set_ylim(*ylim)
    ax.set_yticks(yticks)
    if legend:
        ax.legend(loc="upper right", bbox_to_anchor=(1.03, 1.07), ncol=2, markerscale=0.6, columnspacing=0.8, handletextpad=0.5, fontsize=fontsize_set - 4, frameon=False)
    style_axis(ax)
for col_idx, fp in enumerate(domain_pairs):
    ax = plt.subplot(3, 4, col_idx + 1)
    sub = dfA[dfA["field_pair"] == fp]
    vals_top, vals_other, err_top, err_other, pvals = [], [], [], [], []
    for v in variables:
        ht = sub[(sub["variable"] == v) & (sub["group"] == "Top 10%")]
        lo = sub[(sub["variable"] == v) & (sub["group"] == "Others")]
        vals_top.append(np.nan if ht.empty else ht["pivot_probability"].iloc[0])
        vals_other.append(np.nan if lo.empty else lo["pivot_probability"].iloc[0])
        err_top.append([0, 0] if ht.empty else [ht["stderr_lower"].iloc[0], ht["stderr_upper"].iloc[0]])
        err_other.append([0, 0] if lo.empty else [lo["stderr_lower"].iloc[0], lo["stderr_upper"].iloc[0]])
        pvals.append(np.nan if ht.empty else ht["p_value"].iloc[0])
    ylim, yticks = ((0, 0.2), [0, 0.1, 0.2]) if col_idx in [0, 2] else ((0, 0.4), [0, 0.2, 0.4]) if col_idx == 1 else ((0, 0.80), [0, 0.4, 0.80])
    draw_two_group_bar(ax, vals_top, vals_other, np.array(err_top).T, np.array(err_other).T, pvals, "Pivot probability", ylim, yticks, col_idx, legend=(col_idx == 0), mode="prob")
for col_idx, fp in enumerate(domain_pairs):
    ax = plt.subplot(3, 4, col_idx + 5)
    sub = dfB[dfB["field_pair"] == fp]
    vals_top, vals_other, err_top, err_other, pvals = [], [], [], [], []
    for v in variables:
        ht = sub[(sub["variable"] == v) & (sub["group"] == "Top 10%")]
        lo = sub[(sub["variable"] == v) & (sub["group"] == "Others")]
        vals_top.append(np.nan if ht.empty else ht["ate"].iloc[0])
        vals_other.append(np.nan if lo.empty else lo["ate"].iloc[0])
        err_top.append(np.nan if ht.empty else ht["stderr"].iloc[0])
        err_other.append(np.nan if lo.empty else lo["stderr"].iloc[0])
        pvals.append(np.nan if ht.empty else ht["p_value"].iloc[0])
    draw_two_group_bar(ax, vals_top, vals_other, err_top, err_other, pvals, "ATE (hit papers)", (0, 1.15), [0, 0.5, 1.0], col_idx, legend=(col_idx == 0), mode="ate")
radar_group_colors = {
    "HPLR": "#ED746B",   # High-prob Low-return
    "LPHR": "#4CA4D0",   # Low-prob High-return
    "HPHR": "#E7C66B",   # High-prob High-return
}
radar_plot_groups = ["HPLR", "LPHR", "HPHR"]
radar_group_labels = {"HPLR": "HPLR","LPHR": "LPHR","HPHR": "HPHR"}
radar_variable_order = ["A", "B", "C", "D", "E", "F"]
dfC["field_pair"] = dfC["field_pair"].astype(str).str.strip()
dfC["group"] = dfC["group"].astype(str).str.strip()
dfC["variable_letter"] = dfC["variable_letter"].astype(str).str.strip()
dfC["variable_label"] = dfC["variable_label"].astype(str).str.strip()
dfC["scaled_value"] = pd.to_numeric(dfC["scaled_value"], errors="coerce")
theta_grid = np.linspace(0, 2 * np.pi, 200)
for col_idx, fp in enumerate(domain_pairs):
    ax = plt.subplot(3, 4, col_idx + 9, projection="polar")
    fp_clean = str(fp).strip()
    sub = dfC[dfC["field_pair"] == fp_clean].copy()
    variable_info = ( sub[["variable_letter", "variable_label"]].drop_duplicates().copy())
    variable_info = variable_info[variable_info["variable_letter"].isin(radar_variable_order)].copy()
    variable_info["letter_order"] = variable_info["variable_letter"].map({letter: i for i, letter in enumerate(radar_variable_order)})
    variable_info = variable_info.sort_values("letter_order")
    variable_label_order = variable_info["variable_label"].tolist()
    variable_letters = variable_info["variable_letter"].tolist()
    n_features = len(variable_label_order)
    angles = np.linspace(0, 2 * np.pi, n_features, endpoint=False).tolist()
    closed_angles = angles + [angles[0]]
    ax.set_theta_zero_location("W")
    ax.set_theta_direction(-1)
    ax.set_ylim(0, 1)
    ax.set_yticks([0, 0.5, 1.0])
    ax.set_yticklabels([], fontsize=fontsize_set - 2)
    ax.set_xticks(angles)
    ax.set_xticklabels([])
    ax.grid(False)
    grid_color = "gray"
    grid_alpha = 0.5
    radii = [0, 0.5, 1.0]
    for r in radii:
        linewidth_outer = 3 if r == 1.0 else 1.5
        if r == 0:
            dashes_cur = [2, 1]
        elif r == 0.5:
            dashes_cur = [6, 3]
        else:
            dashes_cur = [3, 1.5]
        ax.plot(theta_grid, np.full_like(theta_grid, r), color="gray", linestyle=" ", dashes=dashes_cur, linewidth=linewidth_outer, alpha=grid_alpha, zorder=1)
    for angle in angles:
        ax.plot( [angle, angle], [0, 1], color="gray", linestyle=" ", dashes=[6, 3], linewidth=2, alpha=grid_alpha, zorder=1)
    for k in ["start", "end", "polar", "inner"]:
        if k in ax.spines:
            ax.spines[k].set_edgecolor(grid_color)
            ax.spines[k].set_alpha(grid_alpha)
    ax.spines["polar"].set_visible(False)
    if n_features == 6:
        r_offsets = [1.10, 1.10, 1.10, 1.10, 1.13, 1.13]
    else:
        r_offsets = [1.12] * n_features
    for idx, (angle, label) in enumerate(zip(angles, variable_letters)):
        ax.text( angle, r_offsets[idx], label, ha="center", va="center", fontsize=fontsize_set, color="black", fontname="Arial", zorder=50, clip_on=False)
    for group in radar_plot_groups:
        group_sub = sub[sub["group"] == group].copy()
        if group_sub.empty:
            print(f"[warn] missing group: {fp_clean}, {group}")
            continue
        values = []
        for label in variable_label_order:
            row = group_sub[group_sub["variable_label"] == label]
            if row.empty:
                values.append(np.nan)
            else:
                values.append(float(row["scaled_value"].iloc[0]))
        values = np.asarray(values, dtype=float)
        values = np.where(np.isfinite(values), values, 0.5)
        closed_values = np.concatenate([values, [values[0]]])
        ax.plot(closed_angles, closed_values, "o-", linewidth=3, markersize=12, label=radar_group_labels.get(group, group),
            color=radar_group_colors[group], zorder=5)
    ax.legend( loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=3, fontsize=fontsize_set - 2, frameon=False,
            handlelength=1, handletextpad=0.3, columnspacing=0.8, markerfirst=True, numpoints=1, scatterpoints=1, markerscale=1)
plt.tight_layout(h_pad=3, w_pad=3)
plt.show()

