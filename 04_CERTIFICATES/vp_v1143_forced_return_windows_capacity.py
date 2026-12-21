#!/usr/bin/env python3
"""D0-PHASE-UNFOLD-002. Evaluate two chosen recipes and their alternatives."""
import json
import math

from cert_runtime import output_path


def phi_euler(n):
    return sum(math.gcd(i, n) == 1 for i in range(n))


def main():
    d = 2
    roles = d*d
    signed = 2*roles
    low = signed+1
    mid, high = low+d, low+roles
    total = low+mid+high
    degree = low+mid
    qt, mt = math.lcm(roles, mid), roles+3
    b = roles+1
    length = 2*total+b
    qe, me = 2*b*length, b*degree+high
    count = phi_euler(qe)
    depth, remainder = divmod(count, signed)

    if (qt, mt, degree, qe, me, count, depth, remainder) != (44, 7, 20, 710, 113, 280, 35, 0):
        raise AssertionError("Unexpected window data")
    if qt != roles*mid or phi_euler(qt) != degree:
        raise AssertionError("Terminal branch count differs from terminal degree")
    first_error = abs(qt/mt - math.tau)
    second_error = abs(qe/me - math.tau)
    if first_error >= 0.003 or second_error >= 1e-6:
        raise AssertionError("Window outside the specified ratio tolerance")

    controls = {}
    for q in (roles*low, roles*10, roles*12, roles*high, signed*mid):
        number = phi_euler(q)
        matches = number == degree
        if matches or q == qt:
            raise AssertionError(f"Unexpected terminal match at {q}")
        controls[f"first_alt_{q}"] = dict(q=q, phi=number, matches_d13=matches, reason_pass=q == qt)
    for q in (b*length, 2*roles*length, 2*b*(2*total), qe-1, qe+1):
        number = phi_euler(q)
        matches = number == signed*depth
        if matches != (q in (355, 568)) or q == qe:
            raise AssertionError(f"Unexpected second-window match at {q}")
        controls[f"second_alt_{q}"] = dict(q=q, phi=number, omega8_divisible=number % signed == 0,
                                           omega8_quotient=number/signed, matches_depth35=matches)
    neighbours = {f"phi_{n}": phi_euler(n) for q in (qt, qe) for n in (q-1, q, q+1)}
    for q in (qt, qe):
        if any(neighbours[f"phi_{q}"] == neighbours[f"phi_{q+i}"] for i in (-1, 1)):
            raise AssertionError(f"Adjacent totients agree at {q}")

    return dict(
        D2=d, ABCD=roles, Omega8=signed, V9=low, V11=mid, V13=high, V_total=total,
        first_return=dict(qT=qt, qT_expected=roles*mid, mT=mt, qT_over_mT=qt/mt,
                          distance_to_2pi=first_error, phi_euler_qT=phi_euler(qt), d13=degree),
        second_return=dict(B=b, L=length, qEW=qe, mEW=me, qEW_over_mEW=qe/me,
                           distance_to_2pi=second_error, phi_euler_qEW=count, depthEW=depth),
        negative_controls=controls, window_sharpness=neighbours,
        status="PASS_V11_43_FORCED_RETURN_WINDOWS_CAPACITY",
        notes=["The moduli 355 and 568 share the totient 280 with 710.",
               "355 omits the orientation factor. 568 uses four roles in place of five pointed labels.",
               "The count alone does not select the window."])


if __name__ == "__main__":
    out = main()
    output_path(__file__, "vp_v1143_forced_return_windows_capacity_results.json").write_text(
        json.dumps(out, indent=2), encoding="utf-8")
    first, second = out["first_return"], out["second_return"]
    lines = ["# Finite return windows", "", out["status"], "",
             f"- {first['qT']}/{first['mT']} gives {first['d13']} unit classes.",
             f"- {second['qEW']}/{second['mEW']} gives {second['phi_euler_qEW']} unit classes "
             f"and depth {second['depthEW']}.", "", *out["notes"], ""]
    output_path(__file__, "vp_v1143_forced_return_windows_capacity.md").write_text(
        "\n".join(lines), encoding="utf-8")
    print(out["status"])
