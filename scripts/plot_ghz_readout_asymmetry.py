"""Plot sign-specific GHZ readout probabilities at a fixed mean error rate."""

import math

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from bell_bases import ROOT
from ghz_readout import theory_success


def plot(rows):
    rows = sorted(rows, key=lambda row: row["error_1_to_0"])
    rates = [row["error_1_to_0"] for row in rows]
    total_error = rows[0]["error_0_to_1"] + rates[0]
    phase = math.radians(rows[0]["abs_phi_deg"])
    grid = [rates[0] + (rates[-1] - rates[0]) * i / 200 for i in range(201)]
    theory = [theory_success(phase, total_error - rate, rate) for rate in grid]
    symmetric, _ = theory_success(phase, total_error / 2, total_error / 2)

    style = {"font.size": 8, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
             "mathtext.fontset": "stixsans", "axes.linewidth": 0.65, "pdf.fonttype": 42}
    for language in ("en", "de"):
        german = language == "de"

        def decimal(value, digits):
            number = f"{value:.{digits}f}".rstrip("0").rstrip(".")
            return number.replace(".", ",") if german else number

        with plt.rc_context(style):
            fig, ax = plt.subplots(figsize=(148 / 25.4, 76 / 25.4))
            fig.subplots_adjust(left=0.16, right=0.83, bottom=0.19, top=0.82)
            ax.axhline(100 * symmetric, color="0.52", ls=(0, (2, 3)), lw=0.7)
            ax.axvline(50 * total_error, color="0.82", lw=0.6, zorder=0)

            for index, (sign, color, line, marker, label) in enumerate([
                ("plus", "#006595", "-", "o", r"$\varphi=+a_0$"),
                ("minus", "#9E4717", "--", "^", r"$\varphi=-a_0$"),
            ]):
                curve = [100 * pair[index] for pair in theory]
                ax.plot([100 * rate for rate in grid], curve, color=color, ls=line, lw=1.15)
                ax.plot([100 * rate for rate in rates],
                        [100 * row[f"p_success_{sign}_qubi"] for row in rows],
                        ls="none", marker=marker, ms=3.9, mec=color, mfc="none", mew=0.8)
                ax.annotate(label, (1.0, curve[-1]), xycoords=("axes fraction", "data"),
                            xytext=(5, 0), textcoords="offset points", va="center", color=color)

            reference = "Gleiche Fehlerraten" if german else "Equal error rates"
            ax.annotate(f"{reference}\n{decimal(100 * symmetric, 5)} %",
                        (1.0, 100 * symmetric), xycoords=("axes fraction", "data"),
                        xytext=(5, 0), textcoords="offset points", va="center",
                        fontsize=7, color="0.30")
            ax.set(xlim=(-0.035, 2.035), ylim=(93.91555, 93.92230))
            ax.set_yticks([93.916, 93.918, 93.920, 93.922])
            ax.yaxis.set_major_formatter(FuncFormatter(
                lambda y, _: f"{y:.3f}".replace(".", ",") if german else f"{y:.3f}"))
            ax.set_ylabel("Vorzeichen richtig erkannt (%)" if german
                          else "Correct sign decisions (%)")

            # A point has a unique pair of error rates. The upper scale displays its other rate.
            def other_rate(rate_percent):
                return 100 * total_error - rate_percent

            upper = ax.secondary_xaxis("top", functions=(other_rate, other_rate))
            rate_label = "Auslesefehler" if german else "Readout error"
            ax.set_xlabel(rate_label + r" $1\!\to\!0$ (%)")
            upper.set_xlabel(rate_label + r" $0\!\to\!1$ (%)")
            for axis in (ax, upper):
                axis.set_xticks([0, 0.5, 1, 1.5, 2])
                axis.xaxis.set_major_formatter(FuncFormatter(lambda x, _: decimal(x, 1)))
                axis.tick_params(direction="in", length=3, width=0.65)

            if german:
                target = ROOT / "docs/figures/ghz-readout-asymmetry.pdf"
                fig.savefig(target, metadata={"CreationDate": None, "ModDate": None})
            else:
                fig.savefig(ROOT / "figures/ghz-readout-asymmetry.png", dpi=600)
            plt.close(fig)
