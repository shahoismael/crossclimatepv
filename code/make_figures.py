"""Draws all figures of the paper (Figures 1 to 5 and S1 to S6) from the final result files."""
import numpy as np, pandas as pd
from fig_style import *
import v6_tables as v
F, A, SET = v.F, v.A, v.SET; M = ["MLP", "LSTM", "Transformer", "GBM"]; NAME = dict(zip(M, ["MLP", "LSTM", "Transformer", "Gradient boosting"])); TICK = ["MLP", "LSTM", "Transformer", "Gradient\nboosting"]
C = {"MLP": (BLUE, "o"), "LSTM": (ORANGE, "^"), "Transformer": (GREEN, "D"), "GBM": (PURPLE, "s")}; S3 = (42, 7, 123); T = lambda s: "0.00" if s in ("-0.00", "+0.00") else s.replace("-", "\u2212")
g = pd.read_csv(F/"v6_gaps.csv").set_index(["Set", "Model", "Ref"]); ci = pd.read_csv(F/"v6_intervals.csv").set_index(["Set", "Model", "Ref"])
def clean(ax, axis="both"):
    ax.grid(axis=axis, color="#E6E6E6", lw=0.6); ax.set_axisbelow(True); [ax.spines[s].set_visible(False) for s in ("top", "right")]
def title(ax, t, pad=4): ax.set_title(t, loc="left", fontsize=8, weight="bold", pad=pad)

def fig1():
    from matplotlib.patches import FancyBboxPatch
    fig = plt.figure(figsize=(W2, 5.0)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    K = dict(data="#DCEAF5", prep="#FBEBD3", model="#E3F1E6", exp="#F3F3F3", ctrl="#F1E4EE"); step = 3.4
    def box(x, y, w, h, head, body, c):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8", fc=c, ec="#333333", lw=0.8)); L = body.split("\n"); top = y + h/2 + step*len(L)/2
        ax.text(x + w/2, top, head, ha="center", va="center", weight="bold"); [ax.text(x + w/2, top - step*(i + 1), l, ha="center", va="center") for i, l in enumerate(L)]
    def arrow(x, y0, y1): ax.annotate("", (x, y1), (x, y0), arrowprops=dict(arrowstyle="-|>", lw=0.9, color="#333333", shrinkA=0, shrinkB=0, mutation_scale=8))
    X = [2, 26.5, 51, 75.5]; w = 22.5; mid = [x + w/2 for x in X]
    for x, h, b in zip(X, A, ["BWh\n1 site, 15 min", "Cwa\n37 sites, 15 min", "Cfa\n299 sites, 30 min", "BSk, BWh, Cfa, Dfb\n8 sites, 15 min"]): box(x, 86, w, 12.5, h, b, K["data"])
    for m in mid: arrow(m, 86, 82.5)
    box(2, 72.5, 96, 10, "Common format", "One time step per archive; power divided by the capacity of each site (99.5th percentile)", K["prep"]); arrow(50, 72.5, 69)
    box(2, 56, 96, 13, "Evaluation protocol", "Split by time into 70% training, 15% validation and 15% test\nInputs: past power, time of day and day of year. Measure: skill score relative to a reference forecast", K["prep"]); arrow(50, 56, 52.5)
    box(2, 39.5, 96, 13, "Models (up to 100,000 training examples, three or five seeds)", "MLP, LSTM, Transformer and gradient boosting\nReferences: persistence, clear-sky persistence, combined reference", K["model"])
    for m in (17.25, 50, 82.75): arrow(m, 39.5, 36)
    for x, h, b in zip((2, 34.75, 67.5), ["Transfer matrix", "Three-archive training", "Variable periods"], ["4 training \u00d7 4 test archives\nOne step, 30, 60 and 180 min ahead", "Train on three archives,\ntest on the fourth", "Errors after recent\nchanges in power"]): box(x, 23, 30.5, 13, h, b, K["exp"])
    arrow(17.25, 23, 19.5)
    box(2, 1.5, 96, 18, "Ten controls on the transfer gap", "A sampling interval     B number of sites     C reference forecast     D unseen site\nE installation size     F irradiance input     G tuning     H archive removal\nI season     J site clear-sky profile", K["ctrl"])
    save(fig, "Fig1_study_design")

def matrix(r, name):
    S = SET["one step"]; fig, axs = plt.subplots(2, 2, figsize=(W2, 5.0), sharex=True, sharey=True); fig.subplots_adjust(left=0.13, right=0.86, top=0.95, bottom=0.09, wspace=0.08, hspace=0.17)
    for k, (ax, m) in enumerate(zip(axs.flat, M)):
        c = v.cube(m, S, r); Q = np.array([[np.mean([np.nanmean(x) for (a, b, s), x in c.items() if (a, b) == (i, j)]) for j in range(4)] for i in range(4)]); print(name, m, Q.round(3).tolist())
        im = ax.imshow(Q, cmap="RdBu", vmin=-0.4, vmax=0.4, aspect="auto")
        for i in range(4):
            for j in range(4): ax.text(j, i, T(f"{Q[i, j]:+.2f}"), ha="center", va="center", color="white" if abs(Q[i, j]) > 0.27 else "black", weight="bold" if i == j else "normal")
            ax.add_patch(plt.Rectangle((i - .47, i - .47), .94, .94, fill=False, ec="black", lw=1.4))
        ax.set_xticks(range(4), A); ax.set_yticks(range(4), A); ax.tick_params(length=0); title(ax, f"({'abcd'[k]}) {NAME[m]}")
    fig.supxlabel("Test archive", fontsize=8, x=0.495); fig.supylabel("Training archive", fontsize=8)
    cb = fig.colorbar(im, cax=fig.add_axes([0.885, 0.2, 0.02, 0.62]), extend="min" if r == "cs" else "neither"); cb.set_label("Skill score"); cb.outline.set_linewidth(0.6); save(fig, name)

def fig3():
    S = ["one step", "30 min", "60 min", "180 min"]; X = range(4); fig, axs = plt.subplots(1, 3, figsize=(W2, 3.1), sharey=True); fig.subplots_adjust(left=0.085, right=0.99, top=0.77, bottom=0.15, wspace=0.07)
    for ax, r, t in zip(axs, ("pers", "cs", "cb"), ("(a) Persistence", "(b) Clear-sky persistence", "(c) Combined reference")):
        for m, (c, k) in C.items():
            d = g.loc[[(s, m, r) for s in S]]; ax.plot(X, d.same, color=c, marker=k, ms=4.2, lw=1.3, label=NAME[m]); ax.plot(X, d.transf, color=c, marker=k, ms=4.2, lw=1.3, ls="--", mfc="white")
        ax.axhline(0, color="black", lw=0.8); ax.set_xticks(X, ["1 step", "30", "60", "180"]); ax.set_xlabel("Forecast horizon (min)"); title(ax, t); clean(ax)
    axs[0].set_ylabel("Skill score"); h, l = axs[0].get_legend_handles_labels(); h += [plt.Line2D([], [], color="black", lw=1.3), plt.Line2D([], [], color="black", lw=1.3, ls="--")]; l += ["Training archive", "Other archives"]
    fig.legend(h, l, ncol=6, loc="upper center", frameon=False, columnspacing=1.0, handletextpad=0.4); save(fig, "Fig3_horizon_transfer")

def fig4():
    i = pd.read_csv(F/"v6_interval_test.csv").groupby(["Model", "train", "test"]).pers.mean(); fig, axs = plt.subplots(1, 2, figsize=(W2, 3.2)); fig.subplots_adjust(left=0.09, right=0.99, top=0.76, bottom=0.13, wspace=0.22); x = np.arange(4)
    for j, (a, b, c, l) in enumerate([("m30", "m30", BLUE, "Trained and tested at 30 min"), ("c15", "c15", "#56B4E9", "Trained and tested at 15 min"), ("c15", "m30", ORANGE, "Trained at 15, tested at 30 min"), ("m30", "c15", "#E69F00", "Trained at 30, tested at 15 min")]): axs[0].bar(x + (j - 1.5)*.2, [i[m, a, b] for m in M], .19, color=c, label=l)
    for j, (s, r, c, l) in enumerate([("one step", "pers", "#999999", "Persistence, native intervals"), ("one step at 30 min", "pers", BLUE, "Persistence, all at 30 min"), ("one step", "cs", "#D9B3CC", "Clear-sky, native intervals"), ("one step at 30 min", "cs", PURPLE, "Clear-sky, all at 30 min")]):
        y = np.array([g.loc[(s, m, r), "gap"] for m in M]); e = np.array([[y[k] - ci.loc[(s, m, r), "lo"], ci.loc[(s, m, r), "hi"] - y[k]] for k, m in enumerate(M)]).T; axs[1].bar(x + (j - 1.5)*.2, y, .19, color=c, label=l, yerr=e, error_kw=dict(lw=0.8, capsize=1.8, ecolor="black"))
    for ax, t, y in zip(axs, ("(a) Same sites, no transfer", "(b) Transfer between archives"), ("Skill score", "Transfer gap")):
        ax.axhline(0, color="black", lw=0.8); ax.set_xticks(range(4), TICK); ax.tick_params(axis="x", length=0); ax.set_ylabel(y); title(ax, t, 34); clean(ax, "y"); ax.legend(ncol=2, loc="lower left", bbox_to_anchor=(-0.14, 0.99), frameon=False, fontsize=6.8, labelspacing=0.2, handlelength=1.2, columnspacing=0.8)
    save(fig, "Fig4_interval")

def fig5():
    fig, axs = plt.subplots(1, 2, figsize=(W2, 3.0), sharey=True); fig.subplots_adjust(left=0.09, right=0.99, top=0.80, bottom=0.13, wspace=0.05); x = np.arange(4)
    for ax, s, p, t in zip(axs, ("one step", "180 min"), ("one step profile", "180 min profile"), ("(a) One step ahead", "(b) 180 min ahead")):
        b = s + " at 30 min"
        for j, (n, col, c, l) in enumerate([(s, "gap", "#999999", "Native intervals"), (b, "gap", BLUE, "30 min"), (b, "gap_season", "#E69F00", "30 min, seasons aligned"), (p, "gap", GREEN, "30 min, site clear-sky profile")]):
            y = np.array([g.loc[(n, m, "pers"), col] for m in M]); e = np.array([[y[k] - ci.loc[(n, m, "pers"), "lo"], ci.loc[(n, m, "pers"), "hi"] - y[k]] for k, m in enumerate(M)]).T if col == "gap" and n != p else None
            ax.bar(x + (j - 1.5)*.2, y, .19, color=c, label=l, yerr=e, error_kw=dict(lw=0.8, capsize=1.8))
        ax.axhline(0, color="black", lw=0.8); ax.set_xticks(range(4), TICK); ax.tick_params(axis="x", length=0); title(ax, t); clean(ax, "y")
    axs[0].set_ylabel("Transfer gap"); h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, ncol=4, loc="upper center", frameon=False, columnspacing=1.2, handlelength=1.2); save(fig, "Fig5_site_profile")

def horizons():
    S = ["one step", "30 min", "60 min", "180 min"]; H0 = {a: [30 if a == "Ausgrid" else 15, 30, 60, 180] for a in A}; nr = lambda sse, n: 100*np.nanmean(np.where(n >= 2, np.sqrt(sse/np.maximum(n, 1)), np.nan))
    for name, ylab, sk in (("FigS1_horizon_by_archive", "Skill score relative to persistence", True), ("FigS2_horizon_rmse", "Normalized RMSE (% of site capacity)", False)):
        fig, axs = plt.subplots(2, 2, figsize=(W2, 4.8), sharex=True, sharey=True); fig.subplots_adjust(left=0.09, right=0.98, top=0.88, bottom=0.10, hspace=0.18, wspace=0.07)
        for j, (ax, a) in enumerate(zip(axs.flat, A)):
            k0 = 1 if a == "Ausgrid" else 0; hh = H0[a][k0:]; ss = S[k0:]
            if not sk:
                for r, c, ls, l in (("pers", "black", "--", "Persistence"), ("cs", "#777777", "-.", "Clear-sky persistence"), ("cb", "#777777", ":", "Combined reference")): ax.plot(hh, [nr(v.REF[SET[s][j]][r][0].sum(1), v.REF[SET[s][j]]["n"][0].sum(1)) for s in ss], color=c, ls=ls, lw=1.2, label=l)
            for m, (c, k) in C.items():
                y = [[np.nanmean(v.skill(m, SET[s][j], SET[s][j], q, "pers")) if sk else nr(v.P[m, SET[s][j], SET[s][j], q][0].sum(1), v.REF[SET[s][j]]["n"][0].sum(1)) for q in S3] for s in ss]
                ax.errorbar(hh, np.mean(y, 1), yerr=np.std(y, 1, ddof=1), color=c, marker=k, ms=4.2, lw=1.2, capsize=2.2, elinewidth=0.8, label=NAME[m])
            ax.set_xscale("log"); ax.set_xticks([15, 30, 60, 180], ["15", "30", "60", "180"]); ax.minorticks_off(); ax.set_xlim(13, 210); title(ax, f"({'abcd'[j]}) {a}"); clean(ax); ax.set_ylim(bottom=0)
        fig.supxlabel("Forecast horizon (min)", fontsize=8); fig.supylabel(ylab, fontsize=8); h, l = axs[0, 0].get_legend_handles_labels(); fig.legend(h, l, ncol=4, loc="upper center", frameon=False, columnspacing=1.2); save(fig, name)

def figS4():
    nr = lambda m, a, b, s: np.nanmean(np.where(v.REF[b]["n"][0].sum(1) >= 2, np.sqrt(v.P[m, a, b, s][0].sum(1)/np.maximum(v.REF[b]["n"][0].sum(1), 1)), np.nan)); fig, axs = plt.subplots(2, 1, figsize=(W2, 4.3), sharex=True); fig.subplots_adjust(left=0.08, right=0.99, top=0.89, bottom=0.07, hspace=0.22)
    for ax, s, t in zip(axs, ("one step", "180 min"), ("(a) One step ahead", "(b) 180 min ahead")):
        S = SET[s]
        for q, m in enumerate(M):
            for j in range(4):
                own = np.mean([nr(m, S[j], S[j], z) for z in S3]); y = 100*(np.mean([nr(m, S[i], S[j], z) for z in S3 for i in range(4) if i != j])/own - 1); ax.bar(j + (q - 1.5)*.2, y, .19, color=C[m][0], label=NAME[m] if j == 0 else None); ax.text(j + (q - 1.5)*.2, y + .5, f"{y:.0f}", ha="center", va="bottom", fontsize=7)
        ax.set_xticks(range(4), A); ax.tick_params(axis="x", length=0); ax.set_ylabel("Increase in nRMSE (%)"); title(ax, t); clean(ax, "y"); ax.margins(y=0.1)
    h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, ncol=4, loc="upper center", frameon=False); save(fig, "FigS4_transfer_penalty")

def figS5():
    w = pd.read_csv(F/"v6_weather.csv"); w = w[w.Model == "GBM"]; R = 100*w.groupby(["Dataset", "Features", "Seed"]).nRMSE.mean().groupby(["Dataset", "Features"]).mean().unstack(); B = ["DKASC", "HKUST", "PVDAQ"]; print(R)
    fig, ax = plt.subplots(figsize=(W2, 2.0)); fig.subplots_adjust(left=0.10, right=0.74, top=0.90, bottom=0.21)
    for i, x in enumerate(B):
        a, b = R.loc[x, "common"], R.loc[x, "common+weather"]; y = 100*(b/a - 1); ax.barh(i, y, 0.55, color=BLUE if y < 0 else ORANGE); ax.text(y + (-.4 if y < 0 else .4), i, T(f"{y:+.1f}%"), ha="right" if y < 0 else "left", va="center"); ax.text(1.05, i, f"{a:.1f} to {b:.1f}", transform=ax.get_yaxis_transform(), va="center")
    ax.text(1.05, -0.62, "nRMSE (% of capacity)", transform=ax.get_yaxis_transform(), va="center", weight="bold"); ax.axvline(0, color="black", lw=0.8); ax.set_yticks(range(3), B); ax.set_ylim(2.5, -.5); ax.margins(x=0.18); ax.set_xlabel("Change in nRMSE after adding weather inputs (%)"); clean(ax, "x"); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False); save(fig, "FigS5_weather_inputs")

def figS6():
    fig, axs = plt.subplots(2, 1, figsize=(W2, 4.6), sharex=True); fig.subplots_adjust(left=0.09, right=0.99, top=0.88, bottom=0.07, hspace=0.2)
    for ax, q0, s, t in zip(axs, ("c15", "m30"), ("one step", "one step at 30 min"), ("(a) Native intervals", "(b) All archives at 30 min")):
        S = SET[s]
        for a, m in enumerate(M):
            for j in range(4):
                X = j + (a - 1.5)*.2; k = lambda tr: [np.nanmean(v.skill(m, tr, S[j], z, "pers")) for z in S3]; l = k(f"{q0}_LOCO_{A[j]}"); ax.bar(X, np.mean(l), .19, color=C[m][0], yerr=np.std(l, ddof=1), capsize=2, error_kw=dict(lw=0.8), label=NAME[m] if j == 0 else None)
                f = a + j == 0; ax.scatter(X, np.mean(k(S[j])), marker="o", s=18, fc="white", ec="black", lw=0.9, zorder=4, label="Trained on same archive" if f else None); ax.scatter(X, np.mean([k(S[i]) for i in range(4) if i != j]), marker="x", s=20, color="black", lw=1.1, zorder=4, label="Trained on one other archive (mean)" if f else None)
        ax.axhline(0, color="black", lw=0.8); ax.set_xticks(range(4), A); ax.tick_params(axis="x", length=0); ax.set_ylabel("Skill score"); title(ax, t); clean(ax, "y")
    h, l = axs[0].get_legend_handles_labels(); o = [l.index(NAME[m]) for m in M] + [l.index("Trained on same archive"), l.index("Trained on one other archive (mean)")]; fig.legend([h[i] for i in o], [l[i] for i in o], ncol=3, loc="upper center", frameon=False, columnspacing=1.4); save(fig, "FigS6_three_archive_training")

fig1(); matrix("pers", "Fig2_transfer_matrix"); fig3(); fig4(); fig5(); horizons(); matrix("cs", "FigS3_transfer_clear_sky"); figS4(); figS5(); figS6()
