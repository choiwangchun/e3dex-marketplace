"""Calculate pipe-rack centre-to-centre spacing in millimetres."""

import argparse
import json
import math


MODES = ("pipe_only", "stagger", "aligned")


def pipe_spacing(
    od1, od2, fod1, fod2,
    ins1=0, ins2=0, flg_ins1=0, flg_ins2=0,
    clearance=25, allowance=0, rounding=25, mode="stagger",
):
    """Return minimum and rounded-up C/C for the specified flange arrangement."""
    if mode not in MODES:
        raise ValueError(f"mode must be one of {', '.join(MODES)}")
    dimensions = (od1, od2, fod1, fod2, ins1, ins2, flg_ins1, flg_ins2, clearance, allowance)
    if any(not math.isfinite(value) or value < 0 for value in dimensions):
        raise ValueError("Dimensions must be finite, non-negative millimetres")
    if od1 == 0 or od2 == 0 or not math.isfinite(rounding) or rounding <= 0:
        raise ValueError("Pipe outside diameters and rounding increment must be positive")

    p1 = od1 / 2 + ins1
    p2 = od2 / 2 + ins2
    f1 = fod1 / 2 + flg_ins1
    f2 = fod2 / 2 + flg_ins2
    cases = [p1 + p2]
    if mode in ("stagger", "aligned"):
        cases.extend([f1 + p2, p1 + f2])
    if mode == "aligned":
        cases.append(f1 + f2)

    minimum = max(cases) + clearance + allowance
    recommended = math.ceil(minimum / rounding) * rounding
    return {"minimum_cc": round(minimum, 2), "recommended_cc": recommended}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, argument_default=argparse.SUPPRESS)
    for name in ("od1", "od2", "fod1", "fod2"):
        parser.add_argument(name, type=float)
    for flag in ("ins1", "ins2", "flg-ins1", "flg-ins2", "clearance", "allowance", "rounding"):
        parser.add_argument(f"--{flag}", type=float)
    parser.add_argument("--mode", choices=MODES)
    try:
        result = pipe_spacing(**vars(parser.parse_args()))
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result))
