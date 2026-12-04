"""Compare GHZ phase recovery for independent failures and a shared fault."""

import math

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from bell_bases import ROOT
from ghz_sign_stats import success_probability


def plot(rows, independent_correct_shot, shared_correct_shot):
    rows = sorted(rows, key=lambda row: row["failure_per_requested_flip"])
    setup = rows[0]
    phase = math.radians(setup["abs_phi_deg"])
    rates = [k / 1000 for k in range(1001)]
    x_curve = [100 * f for f in rates]
    one_percent = next(row for row in rows if row["failure_per_requested_flip"] == 0.01)

    models = [
        ("independent", independent_correct_shot, "#006595", "-", "o"),
        ("shared", shared_correct_shot, "#A4471D", "--", "D"),
    ]
    curves = {}
    for model, correct_shot, *_ in models:
        curves[model] = [
            100 * success_probability(
                correct_shot(phase, setup["error_0_to_1"], setup["error_1_to_0"], f),
                setup["shots"])
            for f in rates
        ]

    style = {"font.size": 8, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
             "mathtext.fontset": "stixsans", "axes.linewidth": 0.65, "pdf.fonttype": 42}
    for german in (False, True):
        labels = {"independent": "Einzelausfälle" if german else "Independent failures",
                  "shared": "Gemeinsamer Ausfall" if german else "Shared fault"}
        with plt.rc_context(style):
            fig, (full, detail) = plt.subplots(1, 2, figsize=(160 / 25.4, 69 / 25.4))
            fig.subplots_adjust(left=0.085, right=0.979, top=0.89, bottom=0.21, wspace=0.24)
            handles = []
            for model, _, color, line, marker in models:
                # The two phase signs coincide within each model. Average the two C results.
                dots = [50 * (row[f"p_success_{model}_plus"] + row[f"p_success_{model}_minus"])
                        for row in rows]
                for ax in (full, detail):
                    ax.plot(x_curve, curves[model], color=color, ls=line, lw=1.15)
                    ax.plot([100 * row["failure_per_requested_flip"] for row in rows], dots,
                            color=color, ls="none", marker=marker, ms=4.2, mew=0.8, mfc="white")
                handles.append(Line2D([], [], color=color, ls=line, lw=1.15, marker=marker,
                                      ms=4.2, mfc="white", mew=0.8, label=labels[model]))

            full.set(xlim=(-2.5, 102.5), ylim=(47.5, 96.5), xticks=[0, 25, 50, 75, 100],
                     yticks=[50, 60, 70, 80, 90])
            full.axhline(50, lw=0.65, color="0.62", ls=":", zorder=0)
            full.legend(handles=handles, loc="upper right", frameon=False, handlelength=2.2)
            full.set_ylabel("Vorzeichen richtig erkannt (%)" if german
                            else "Phase sign identified correctly (%)")
            full.set_title("1000 YXX-Messungen" if german else "1,000 YXX shots",
                           loc="right", fontsize=8, pad=4)

            detail.set(xlim=(-0.16, 5.16), ylim=(90.45, 94.34), xticks=range(6),
                       yticks=[91, 92, 93, 94])
            detail.set_title("Kleine Ausfallraten" if german else "Low failure rates",
                             loc="right", fontsize=8, pad=4)
            low = 100 * one_percent["p_success_independent_theory"]
            high = 100 * one_percent["p_success_shared_theory"]
            detail.vlines(1, low, high, color="0.4", lw=0.75, zorder=1)
            gap = f"{high - low:.3f}"
            note = gap.replace(".", ",") + " Prozentpunkte" if german else gap + " percentage points"
            detail.annotate(note, (1, (low + high) / 2), xytext=(2.12, 92.89),
                            textcoords="data", va="center", fontsize=7,
                            arrowprops={"arrowstyle": "-", "lw": 0.6, "color": "0.4"})
            for ax, tag in ((full, "a"), (detail, "b")):
                ax.set_title(tag, loc="left", fontweight="bold", fontsize=8, pad=4)
                ax.tick_params(direction="in", top=True, right=True, length=3, width=0.65)

            xlabel = ("Ausfallwahrscheinlichkeit pro angefordertem $X$-Gatter (%)" if german
                      else "Failure probability per requested $X$ gate (%)")
            fig.supxlabel(xlabel, fontsize=8, y=0.04)
            if german:
                fig.savefig(ROOT / "docs/figures/ghz-shared-flip-fault.pdf",
                            metadata={"CreationDate": None, "ModDate": None})
            else:
                fig.savefig(ROOT / "figures/ghz-shared-flip-fault.png", dpi=600)
            plt.close(fig)
