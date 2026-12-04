"""Plot the GHZ sign preference before and after averaging over readout masks."""

import math

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter

from bell_bases import ROOT
from ghz_readout import theory_success


def plot(rows):
    rows = sorted(rows, key=lambda row: row["error_1_to_0"])
    phase = math.radians(rows[0]["abs_phi_deg"])
    total_rate = rows[0]["error_1_to_0"] + rows[0]["error_0_to_1"]
    imbalance = [row["error_1_to_0"] - row["error_0_to_1"] for row in rows]
    grid = [imbalance[0] + (imbalance[-1] - imbalance[0]) * i / 200 for i in range(201)]
    raw_curve = []
    for delta in grid:
        plus, minus = theory_success(phase, (total_rate - delta) / 2, (total_rate + delta) / 2)
        raw_curve.append(100 * (plus - minus))

    style = {"font.size": 8, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
             "mathtext.fontset": "stixsans", "axes.linewidth": 0.65, "pdf.fonttype": 42}
    for language in ("en", "de"):
        german = language == "de"
        with plt.rc_context(style):
            fig, ax = plt.subplots(figsize=(148 / 25.4, 76 / 25.4))
            fig.subplots_adjust(left=0.16, right=0.975, bottom=0.21, top=0.89)
            samples = [100 * value for value in imbalance]
            grid_percent = [100 * value for value in grid]
            handles = []
            # With a uniform independent mask, both phases have the same success probability.
            for key, curve, color, line, marker, label in [
                ("unmasked", raw_curve, "#006595", "-", "o",
                 "Ohne Bitflips" if german else "Without bit flips"),
                ("masked", [0.0] * len(grid), "#9E4717", "--", "s",
                 "Mit Bitflip-Mittelung" if german else "With bit-flip averaging"),
            ]:
                ax.plot(grid_percent, curve, color=color, ls=line, lw=1.15)
                gap = [100 * (row[f"p_success_{key}_plus"] - row[f"p_success_{key}_minus"])
                       for row in rows]
                ax.plot(samples, gap, color=color, ls="none", marker=marker, ms=4.2,
                        mec=color, mew=0.8, mfc="none")
                handles.append(Line2D([], [], color=color, ls=line, marker=marker,
                                      mfc="none", ms=4.2, lw=1.15, label=label))
            ax.legend(handles=handles, loc="upper left", frameon=False, handlelength=2.6)
            ax.set(xlim=(-2.07, 2.07), ylim=(-0.0068, 0.0068))
            ax.set_xticks([-2, -1, 0, 1, 2])
            ax.set_yticks([-0.006, -0.003, 0, 0.003, 0.006])

            def format_gap(value, _):
                number = f"{value:.3f}".replace("-", "−") if value else "0"
                return number.replace(".", ",") if german else number

            ax.yaxis.set_major_formatter(FuncFormatter(format_gap))
            ax.tick_params(direction="in", top=True, right=True, length=3, width=0.65)
            unit = "Prozentpunkte" if german else "percentage points"
            ax.set_ylabel(("Erfolgsdifferenz" if german else "Success gap")
                          + rf" $D_+-D_-$ ({unit})")
            ax.set_xlabel(("Differenz der Auslesefehler" if german else "Readout error difference")
                          + rf" $e_{{1\to0}}-e_{{0\to1}}$ ({unit})")
            phase_label = f"{rows[0]['abs_phi_deg']:.4f}"
            if german:
                phase_label = phase_label.replace(".", "{,}")
            ax.set_title(rf"$|\varphi|={phase_label}^\circ$"
                         + "     " + rf"$N={rows[0]['shots']}$", loc="right", fontsize=8)
            if german:
                fig.savefig(ROOT / "docs/figures/ghz-bitflip-averaging.pdf",
                            metadata={"CreationDate": None, "ModDate": None})
            else:
                fig.savefig(ROOT / "figures/ghz-bitflip-averaging.png", dpi=600)
            plt.close(fig)
