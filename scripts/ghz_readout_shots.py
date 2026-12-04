"""Number of YXX measurements needed to identify the sign of a fixed GHZ phase."""

import csv
import math

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from bell_bases import ROOT
from ghz_readout import simulate
from ghz_sign_stats import success_probability, threshold_radians


def calculate():
    # Keep the original phase fixed when changing either the shot count or the readout error.
    phase = threshold_radians()
    readouts = simulate([math.degrees(phase)])
    theory = {}
    rows = []
    for readout in readouts:
        error = readout["readout_error_per_qubit"]
        p = (1 + (1 - 2 * error)**3 * math.sin(phase)) / 2
        curve = {n: success_probability(p, shots=n) for n in range(1, 1401)}
        minimum = next(n for n, value in curve.items() if value >= 0.95)
        theory[error] = curve
        # Include the preceding odd/even pair and two pairs at or above the threshold.
        selected = sorted({1, *range(100, 1401, 100), *range(minimum - 2, minimum + 4)})
        for n in selected:
            plus = success_probability(readout["p_even_given_plus"], shots=n)
            minus = success_probability(readout["p_odd_given_minus"], shots=n)
            rows.append({
                "abs_phi_rad": phase, "abs_phi_deg": math.degrees(phase),
                "readout_error_per_qubit": error, "shots": n, "min_shots_theory": minimum,
                "p_correct_shot_theory": p,
                "p_correct_shot_given_plus": readout["p_even_given_plus"],
                "p_correct_shot_given_minus": readout["p_odd_given_minus"],
                "p_success_qubi_equal_priors": (plus + minus) / 2, "p_success_theory": curve[n],
            })
    return rows, theory


def plot(rows, theory):
    style = {
        "font.size": 8, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "mathtext.fontset": "stixsans", "axes.linewidth": 0.65, "pdf.fonttype": 42,
    }
    with plt.rc_context(style):
        fig, (overview, detail) = plt.subplots(1, 2, figsize=(164 / 25.4, 71 / 25.4))
        fig.subplots_adjust(left=0.082, right=0.975, top=0.89, bottom=0.19, wspace=0.38)
        overview.axhline(95, color="0.55", linestyle=":", linewidth=0.7)
        detail.axhline(0, color="0.55", linestyle=":", linewidth=0.7)
        handles = []
        for error, color, line, marker in [(0.0, "#222222", "-", "o"), (0.01, "#0072B2", "--", "^")]:
            sample = [row for row in rows if row["readout_error_per_qubit"] == error]
            minimum = sample[0]["min_shots_theory"]
            curve = theory[error]
            overview.step(list(curve), [100 * value for value in curve.values()], where="post",
                          color=color, linestyle=line, linewidth=1.1)
            # The close-up uses each curve's own minimum as its origin.
            close = [row for row in sample if -2 <= row["shots"] - minimum <= 3]
            offsets = [row["shots"] - minimum for row in close]
            detail.step(offsets, [100 * (curve[row["shots"]] - 0.95) for row in close],
                        where="post", color=color, linestyle=line, linewidth=1.1)
            markers = dict(linestyle="none", marker=marker, markersize=4,
                           markeredgewidth=0.75, markeredgecolor=color, markerfacecolor="none")
            overview_points = [row for row in sample if row["shots"] == 1 or row["shots"] % 100 == 0]
            overview.plot([row["shots"] for row in overview_points],
                          [100 * row["p_success_qubi_equal_priors"] for row in overview_points], **markers)
            detail.plot(offsets, [100 * (row["p_success_qubi_equal_priors"] - 0.95) for row in close],
                        **markers)
            label = f"{error:.0%}  ($N_{{\\min}}$ = {minimum:,})"
            handles.append(Line2D([], [], color=color, linestyle=line, marker=marker,
                                  markersize=4, markerfacecolor="none", label=label))
        overview.set(xlim=(-28, 1428), ylim=(49, 100), xlabel=r"Number of shots $N$",
                     ylabel="Correct sign decisions (%)")
        overview.set_xticks([1, 400, 800, 1200], ["1", "400", "800", "1,200"])
        overview.set_yticks(range(50, 101, 10))
        overview.legend(handles=handles, loc="lower right", title="Readout error per qubit",
                        frameon=False, handlelength=2.3, fontsize=7, title_fontsize=7)
        overview.set_title(f"$a_0$ = {rows[0]['abs_phi_deg']:.4f}°", loc="right", fontsize=8, pad=4)
        detail.set(xlim=(-2.2, 3.2), ylim=(-0.022, 0.028), xlabel=r"Shot offset $N-N_{\min}$",
                   ylabel="Difference from 95% (percentage points)")
        detail.set_xticks(range(-2, 4))
        detail.set_yticks([-0.02, -0.01, 0, 0.01, 0.02], ["−0.02", "−0.01", "0", "0.01", "0.02"])
        detail.set_title("At the 95% threshold", loc="right", fontsize=8, pad=4)
        for ax, tag in [(overview, "a"), (detail, "b")]:
            ax.tick_params(direction="in", top=True, right=True, length=3, width=0.65)
            ax.text(0, 1.035, tag, transform=ax.transAxes, ha="left", va="bottom",
                    fontweight="bold", fontsize=8)
        (ROOT / "figures").mkdir(exist_ok=True)
        fig.savefig(ROOT / "figures/ghz-readout-shots.png", dpi=600)
        fig.savefig(ROOT / "build/ghz-readout-shots.pdf")
        plt.close(fig)


def main():
    rows, theory = calculate()
    (ROOT / "data").mkdir(exist_ok=True)
    with (ROOT / "data/ghz-readout-shots.csv").open("w", newline="", encoding="ascii") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: f"{value:.16g}" for key, value in row.items()})
    plot(rows, theory)


if __name__ == "__main__":
    main()
