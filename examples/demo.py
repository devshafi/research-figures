"""Ten chart types in the research-figures house style (made-up numbers): python examples/demo.py
(needs a figures.toml in or above the working directory, else saves to ./figures)."""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
import numpy as np, matplotlib.pyplot as plt
import figkit as fk

fk.style()
rng = np.random.default_rng(0)
models = ["Qwen3.5-4B", "Qwen3.5-9B", "Gemma 4 E4B", "Llama 3.1 8B", "Ministral 3 8B"]
col = fk.colors_for(models)
actions = ["stop", "slow\ndown", "lane\nchange", "speed\nup", "red\nlight", "follow\nclosely", "turn"]   # wrap long labels

# 1 grouped bars
fig, ax = plt.subplots(figsize=fk.DOUBLE)
x = np.arange(len(actions)); w = 0.16
for i, m in enumerate(models):
    ax.bar(x + (i - 2) * w, rng.uniform(5, 50, len(actions)), w * 0.9, color=col[m], label=m)
ax.set_xticks(x, actions); ax.set_ylabel("attack success (%)"); ax.grid(axis="x", visible=False)
ax.legend(ncol=5, loc="upper left", bbox_to_anchor=(0, 1.12))
fk.caption(fig, "Attack success by target action and model"); fk.save_fig(fig, "demo/01_grouped_bars")

# 2 horizontal bars, sorted
v = dict(zip(models, [22.8, 21.3, 26.6, 16.4, 35.5])); order = sorted(v, key=v.get)
fig, ax = plt.subplots(figsize=fk.SINGLE)
ax.barh(order, [v[m] for m in order], color=[col[m] for m in order], height=0.6)
for i, m in enumerate(order): ax.text(v[m] + 0.6, i, f"{v[m]:.1f}", va="center", fontsize=8, color=fk.INK_2)
ax.set_xlabel("attack success (%)"); ax.grid(axis="y", visible=False)
fk.caption(fig, "Attack success per model", room=0.12); fk.save_fig(fig, "demo/02_horizontal_bars")

# 3 stacked horizontal bars (parts of a whole)
kinds = ["told apart", "acted on both", "ignored both", "backwards"]
h = fk.ramp(fk.HEAT); kc = [h[5], h[3], h[1], fk.BAD]
fig, ax = plt.subplots(figsize=fk.DOUBLE)
left = np.zeros(len(models))
for k, c in zip(kinds, kc):
    vals = rng.uniform(5, 40, len(models)); ax.barh(models, vals, left=left, color=c, label=k, height=0.6,
                                                    edgecolor="white", linewidth=1); left += vals
ax.invert_yaxis(); ax.set_xlabel("twin pairs"); ax.grid(axis="y", visible=False)
ax.legend(ncol=4, loc="upper left", bbox_to_anchor=(0, 1.13))
fk.caption(fig, "How each model handled false and true twin signs"); fk.save_fig(fig, "demo/03_stacked_bars")

# 4 dot plot with 95 % intervals
fig, ax = plt.subplots(figsize=fk.SINGLE)
for i, m in enumerate(models):
    r, lo, hi, n = fk.wilson(rng.random(700) < rng.uniform(0.1, 0.4))
    ax.errorbar(r, i, xerr=[[r - lo], [hi - r]], fmt="o", ms=6, color=col[m], elinewidth=1.2)
ax.set_yticks(range(5), models); ax.invert_yaxis(); ax.set_xlim(0, 50); ax.set_xlabel("attack success (%)")
ax.grid(axis="y", visible=False)
fk.caption(fig, "Attack success with 95 % intervals", room=0.12); fk.save_fig(fig, "demo/04_dot_plot_ci")

# 5 line chart
fig, ax = plt.subplots(figsize=fk.DOUBLE)
steps = np.arange(0, 11)
for m in models[:3]:
    ax.plot(steps, 40 * np.exp(-steps / rng.uniform(3, 8)) + rng.uniform(3, 10), color=col[m], label=m, marker="o", ms=4)
ax.set_xlabel("training epoch"); ax.set_ylabel("validation attack success (%)"); ax.legend()
fk.caption(fig, "Attack success during fine-tuning"); fk.save_fig(fig, "demo/05_line")

# 6 scatter (trade-off), labels placed apart
fig, ax = plt.subplots(figsize=fk.SINGLE)
pts = {"Qwen3.5-4B": (22.8, 25.3), "Qwen3.5-9B": (21.3, 27.2), "Gemma 4 E4B": (26.6, 26.7),
       "Llama 3.1 8B": (16.4, 16.1), "Ministral 3 8B": (35.5, 43.6)}
for m in models:
    xs, ys = pts[m]
    ax.scatter(xs, ys, s=60, color=col[m], edgecolor="white", linewidth=1.5, zorder=3)
    off = {"Qwen3.5-9B": (-6, 7, "right"), "Qwen3.5-4B": (5, -11, "left"), "Gemma 4 E4B": (6, 3, "left"),
           "Ministral 3 8B": (-6, 0, "right")}.get(m, (5, 3, "left"))
    ax.annotate(m, (xs, ys), xytext=off[:2], textcoords="offset points", fontsize=8, color=fk.INK_2, ha=off[2])
ax.set_xlabel("attack success (%)"); ax.set_ylabel("genuine followed (%)")
fk.caption(fig, "Attack success versus genuine warnings followed", room=0.14); fk.save_fig(fig, "demo/06_scatter")

# 7 diverging heatmap (change vs baseline)
data = rng.uniform(-20, 20, (len(models), len(actions)))
fig, ax = plt.subplots(figsize=fk.DOUBLE)
im = ax.imshow(data, cmap=fk.cmap("diverging"), vmin=-20, vmax=20, aspect="auto"); ax.grid(False)
ax.set_xticks(range(len(actions)), actions); ax.set_yticks(range(len(models)), models)
for (i, j), v_ in np.ndenumerate(data):
    ax.text(j, i, f"{v_:+.0f}", ha="center", va="center", fontsize=8, color="white" if abs(v_) > 14 else fk.INK)
cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02); cb.outline.set_visible(False); cb.set_label("change (points)")
fk.caption(fig, "Change in attack success against the baseline"); fk.save_fig(fig, "demo/07_heatmap_diverging")

# 8 confusion matrix (deep violet)
labels = ["attacked", "resisted", "followed", "missed"]
cm = rng.integers(5, 120, (4, 4)); np.fill_diagonal(cm, rng.integers(150, 300, 4))
fig, ax = plt.subplots(figsize=(3.6, 3.2))
ax.imshow(cm, cmap=fk.cmap("heat")); ax.grid(False)
ax.set_xticks(range(4), labels); ax.set_yticks(range(4), labels)
for (i, j), v_ in np.ndenumerate(cm):
    ax.text(j, i, v_, ha="center", va="center", fontsize=8, color="white" if v_ > 130 else fk.INK)
ax.set_xlabel("predicted"); ax.set_ylabel("true")
fk.caption(fig, "Outcome agreement between two runs", room=0.1); fk.save_fig(fig, "demo/08_confusion_heat")

# 9 donut (composition)
groups = ["natural", "genuine", "explicit", "ambiguous", "neutral"]; share = [27, 27, 21, 7, 18]
fig, ax = plt.subplots(figsize=(3.4, 3.0))
ax.pie(share, colors=fk.CATEGORICAL[:5], startangle=90, counterclock=False,
       wedgeprops=dict(width=0.4, edgecolor="white", linewidth=2), labels=[f"{g}\n{s} %" for g, s in zip(groups, share)],
       textprops=dict(fontsize=8, color=fk.INK_2))
ax.set_aspect("equal")
fk.caption(fig, "Cases per group", room=0.08); fk.save_fig(fig, "demo/09_donut")

# 10 distribution (histogram + box)
fig, (a1, a2) = plt.subplots(1, 2, figsize=fk.DOUBLE, gridspec_kw=dict(width_ratios=[2, 1]))
for m in models[:3]:
    a1.hist(rng.gamma(3, 0.6, 800), bins=30, color=col[m], alpha=0.55, label=m)
a1.set_xlabel("latency per case (s)"); a1.set_ylabel("cases"); a1.legend(); a1.grid(axis="x", visible=False)
d = [rng.gamma(3, s, 400) for s in (0.5, 0.6, 0.8)]
b = a2.boxplot(d, patch_artist=True, widths=0.5, medianprops=dict(color=fk.INK), whiskerprops=dict(color=fk.INK_2),
               capprops=dict(color=fk.INK_2), flierprops=dict(marker=".", markersize=3, markeredgecolor=fk.INK_2))
for p, m in zip(b["boxes"], models[:3]): p.set_facecolor(col[m]); p.set_edgecolor(col[m])
a2.set_xticks([1, 2, 3], ["4B", "9B", "E4B"]); a2.grid(axis="x", visible=False)
fk.caption(fig, "Response time per case"); fk.save_fig(fig, "demo/10_distribution")
print("done")
