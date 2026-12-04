"""Sign recovery when an independently requested X gate can be missed."""

import math

import matplotlib.pyplot as plt

from bell_bases import ROOT
from ghz_sign_stats import success_probability


def plot(rows, theory_correct_shot):
    rows = sorted(rows, key=lambda row: row["failure_per_requested_flip"])
    setup = rows[0]
    phase = math.radians(setup["abs_phi_deg"])
    failure = [k / 1000 for k in range(1001)]
    theory = [
        100 * success_probability(theory_correct_shot(
            phase, setup["error_0_to_1"], setup["error_1_to_0"], f), setup["shots"])
        for f in failure
    ]
    one_percent = next(row for row in rows if row["failure_per_requested_flip"] == 0.01)
    success_at_one = 100 * one_percent["p_success_theory"]
    style = {"font.size": 8, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
             "mathtext.fontset": "stixsans", "axes.linewidth": 0.65, "pdf.fonttype": 42}

    for language in ("en", "de"):
        german = language == "de"
        with plt.rc_context(style):
            fig, (full, detail) = plt.subplots(1, 2, figsize=(160 / 25.4, 69 / 25.4))
            fig.subplots_adjust(left=0.085, right=0.979, top=0.9, bottom=0.22, wspace=0.24)
            for ax, limit in ((full, 1.0), (detail, 0.05)):
                points = [row for row in rows if row["failure_per_requested_flip"] <= limit]
                x = [100 * row["failure_per_requested_flip"] for row in points]
                ax.plot([100 * f for f in failure], theory, color="0.22", lw=1.15,
                        label="Binomialmodell" if german else "Binomial model")
                # The outer ring and central dot remain visible when the two signs agree.
                ax.plot(x, [100 * row["p_success_plus"] for row in points], ls="none",
                        marker="o", ms=5.1, mec="#006595", mfc="white", mew=0.9,
                        label=r"Qubi, $+a_0$")
                ax.plot(x, [100 * row["p_success_minus"] for row in points], ls="none",
                        marker="o", ms=2.05, color="#A4471D", mew=0, label=r"Qubi, $-a_0$")
                ax.tick_params(direction="in", top=True, right=True, length=3, width=0.65)

            full.set(xlim=(-2.5, 102.5), ylim=(47.5, 96.5), xticks=[0, 25, 50, 75, 100],
                     yticks=[50, 60, 70, 80, 90])
            full.set_ylabel("Vorzeichen richtig erkannt (%)" if german
                            else "Phase sign identified correctly (%)")
            full.legend(loc="upper right", frameon=False, handlelength=1.65, fontsize=7.5)
            full.axhline(50, lw=0.65, color="0.62", ls=":", zorder=0)
            full.set_title("1000 YXX-Messungen" if german else "1,000 YXX shots",
                           loc="right", fontsize=8, pad=4)

            detail.set(xlim=(-0.16, 5.16), ylim=(90.45, 94.2), xticks=range(6),
                       yticks=[91, 92, 93, 94])
            detail.set_title("Kleine Ausfallraten" if german else "Low failure rates",
                             loc="right", fontsize=8, pad=4)
            number = f"{success_at_one:.2f}"
            label = number.replace(".", ",") + " %" if german else number + "%"
            detail.annotate(label, (1, success_at_one), xytext=(12, 9),
                            textcoords="offset points", fontsize=7.5,
                            arrowprops={"arrowstyle": "-", "lw": 0.6, "color": "0.4",
                                        "shrinkA": 1.5, "shrinkB": 3.2})
            for ax, tag in ((full, "a"), (detail, "b")):
                ax.set_title(tag, loc="left", fontweight="bold", fontsize=8, pad=4)

            label = ("Ausfallwahrscheinlichkeit pro angefordertem $X$-Gatter (%)" if german
                     else "Failure probability per requested $X$ gate (%)")
            fig.supxlabel(label, fontsize=8, y=0.045)
            if german:
                fig.savefig(ROOT / "docs/figures/ghz-bitflip-failures.pdf",
                            metadata={"CreationDate": None, "ModDate": None})
            else:
                fig.savefig(ROOT / "figures/ghz-bitflip-failures.png", dpi=600)
            plt.close(fig)
