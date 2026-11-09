#!/usr/bin/env python3
"""Two-proportion z-test plus the sensitivity table that decides whether a lift is real.

The point of this file: run the SAME comparison under every reasonable specification.
If significance appears only when observation windows are unequal, it is an artefact.

Usage: import z_test / report, or call sensitivity() with a dict of named specs.
"""
import math


def z_test(x1, n1, x2, n2):
    """Two-proportion z-test, two-tailed. Arm 1 = test, arm 2 = control."""
    if not n1 or not n2:
        return None, None
    p1, p2 = x1 / n1, x2 / n2
    p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return None, None
    z = (p1 - p2) / se
    pv = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))
    return z, pv


def report(label, x1, n1, x2, n2):
    z, pv = z_test(x1, n1, x2, n2)
    p1, p2 = 100 * x1 / n1, 100 * x2 / n2
    lift = (p1 / p2) if p2 else float("nan")
    sig = "SIGNIFICANT" if (pv is not None and pv < 0.05) else "not significant"
    print(f"{label}: test {p1:.3f}% ({x1}/{n1}) vs ctrl {p2:.3f}% ({x2}/{n2})  "
          f"diff {p1 - p2:+.3f}pp  lift {lift:.2f}x  z={z:+.2f} p={pv:.4f}  {sig}")
    return dict(label=label, test_pct=p1, ctrl_pct=p2, diff=p1 - p2, lift=lift, z=z, p=pv)


def sensitivity(specs):
    """specs: {name: (x_test, n_test, x_ctrl, n_ctrl)} ordered loosest -> strictest.

    Print the table and the verdict. If only unequal-window specs are significant,
    the lift is a truncation artefact and must not be reported as a result.
    """
    out = [report(name, *vals) for name, vals in specs.items()]
    sig = [r for r in out if r["p"] is not None and r["p"] < 0.05]
    strictest = out[-1]
    strict_sig = strictest["p"] is not None and strictest["p"] < 0.05
    print()
    # The strictest spec decides. A majority of loose specs agreeing means nothing:
    # they share the same flaw, so they fail together.
    if not sig:
        print("VERDICT: null holds under every specification. Report no detectable effect.")
    elif strict_sig and len(sig) == len(out):
        print("VERDICT: effect survives every specification including the strictest. Real.")
    elif strict_sig:
        print("VERDICT: strictest spec is significant but looser ones are not -- unusual. "
              "Check for a power difference before reporting.")
    else:
        print(f"VERDICT: ARTEFACT RISK. {len(sig)}/{len(out)} specs significant, but the "
              f"strictest ('{strictest['label']}') is NOT (p={strictest['p']:.3f}).")
        print("         Significance that disappears as the method tightens is an artefact, "
              "not a finding. Do not report the lift.")
    return out


if __name__ == "__main__":
    # Illustrative worked example with placeholder counts -- replace with your own pulls.
    sensitivity({
        "as published (full window, skewed source in control)": (1944, 55694, 113, 4289),
        "skewed source removed from control":                   (1944, 55694, 75, 3597),
        "equal 3-day window, partial launch day excluded":      (620, 21753, 34, 1378),
        "identical 7-day window (single platform)":             (237, 2718, 14, 155),
    })
