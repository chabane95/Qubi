"""Pair errors on 000 and the count distribution for a fixed pair of qubits."""

import math

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from bell_bases import ROOT


def plot(rows, theory_pair_probabilities, binomial_weights):
    rows = sorted(rows, key=lambda row: row["failure_per_requested_flip"])
    sample = next(row for row in rows if row["failure_per_requested_flip"] == 0.1)
    shots = sample["shots"]
    mean_error = (sample["error_0_to_1"] + sample["error_1_to_0"]) / 2
    rates = [i / 400 for i in range(401)]
    curves = [theory_pair_probabilities(mean_error, f) for f in rates]
    models = [("independent", 1, "#006595", "-", "o"),
              ("shared", 2, "#A4471D", "--", "D")]

    style = {"font.size": 8, "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
             "mathtext.fontset": "stixsans", "axes.linewidth": 0.65, "pdf.fonttype": 42}
    for german in (False, True):
        labels = {"independent": "Einzelausfälle" if german else "Independent failures",
                  "shared": "Gemeinsamer Ausfall" if german else "Shared fault"}
        with plt.rc_context(style):
            fig, (pairs, counts) = plt.subplots(1, 2, figsize=(164 / 25.4, 70 / 25.4))
            fig.subplots_adjust(left=0.084, right=0.976, top=0.89, bottom=0.20, wspace=0.32)
            handles = []
            for name, column, color, line, marker in models:
                pairs.plot([100 * f for f in rates], [100 * value[column] for value in curves],
                           color=color, ls=line, lw=1.15)
                pairs.plot([100 * row["failure_per_requested_flip"] for row in rows],
                           [100 * row[f"p_11_{name}"] for row in rows], ls="none",
                           marker=marker, ms=4.0, mfc="white", mec=color, mew=0.8)
                handles.append(Line2D([], [], color=color, ls=line, lw=1.15, marker=marker,
                                      ms=4.0, mfc="white", mew=0.8, label=labels[name]))

                weights = binomial_weights(sample[f"p_11_{name}_theory"], shots)
                total = math.fsum(weights)
                # Integer K is the centre of its bin. The test boundary lies between two bins.
                visible = range(49)
                mass = [100 * weights[k] / total for k in visible]
                edges = [k - 0.5 for k in range(len(visible) + 1)]
                counts.stairs(mass, edges, fill=True, lw=0, color=color, alpha=0.13)
                counts.stairs(mass, edges, color=color, ls=line, lw=1.1)

            pairs.legend(handles=handles, loc="upper left", frameon=False, handlelength=2.2)
            pairs.set(xlim=(-2.5, 102.5), ylim=(-0.8, 26.2),
                      xticks=[0, 25, 50, 75, 100], yticks=[0, 5, 10, 15, 20, 25])
            pairs.set_xlabel("Ausfallwahrscheinlichkeit $f$ (%)" if german
                             else "Flip failure probability $f$ (%)")
            pairs.set_ylabel(r"$P(E_0=1,\ E_1=1)$ (%)")
            pairs.set_title(r"$\vert 000\rangle,\ q_0,q_1$", loc="right", fontsize=8, pad=4)

            k = sample["critical_count"]
            counts.axvline(k - 0.5, color="0.35", lw=0.8, ls=":", zorder=0)
            decision = "Gemeinsamer Ausfall" if german else "Shared fault"
            counts.text(k + 0.8, 22.8, rf"$K\geq {k}$ $\rightarrow$ {decision}",
                        ha="left", va="center", fontsize=7)
            counts.set(xlim=(-1.0, 48.5), ylim=(0, 24.7),
                       xticks=[0, 10, 20, 30, 40], yticks=[0, 5, 10, 15, 20])
            counts.set_xlabel("Messungen mit zwei Fehlern $K$" if german
                              else "Shots with both bits wrong, $K$")
            counts.set_ylabel(r"$P(K=k)$ (%)")
            counts.set_title(r"1000 Messungen, $f=10\,\%$" if german
                             else r"1,000 shots, $f=10\%$", loc="right", fontsize=8, pad=4)
            for ax, tag in ((pairs, "a"), (counts, "b")):
                ax.set_title(tag, loc="left", fontweight="bold", fontsize=8, pad=4)
                ax.tick_params(direction="in", top=True, right=True, length=3, width=0.65)

            if german:
                fig.savefig(ROOT / "docs/figures/zero-pair-errors.pdf",
                            metadata={"CreationDate": None, "ModDate": None})
            else:
                fig.savefig(ROOT / "figures/zero-pair-errors.png", dpi=600)
            plt.close(fig)
