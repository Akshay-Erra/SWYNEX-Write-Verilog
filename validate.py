"""Validate CSV inputs, compile with Icarus Verilog and run the testbench."""
import argparse
import csv
import itertools
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = ["case_id", "reset", "enable", "input_a", "input_b", "expected_output"]


def check_bits(values):
    if any(v is None or v == "" for v in values):
        raise ValueError("missing input")
    if any(v not in ("0", "1") for v in values):
        raise ValueError("non-binary input")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--iverilog", default="iverilog")
    parser.add_argument("--vvp", default="vvp")
    parser.add_argument("--ivl-base", help="Optional Icarus lib/ivl directory")
    args = parser.parse_args()
    with (ROOT / "inputs/practice-data.csv").open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError("unexpected CSV columns")
        rows = list(reader)
    combinations = []
    ids = set()
    for row in rows:
        bits = tuple(row[k] for k in FIELDS[1:])
        check_bits(bits)
        if not row["case_id"] or row["case_id"] in ids:
            raise ValueError("missing or duplicate case ID")
        ids.add(row["case_id"])
        combinations.append(bits[:4])
    if len(rows) != 16 or set(combinations) != set(itertools.product("01", repeat=4)):
        raise ValueError("expected all 16 unique input combinations")

    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        (temp / "vectors.mem").write_text(
            "\n".join("".join(row[k] for k in FIELDS[1:]) for row in rows) + "\n",
            encoding="ascii")
        command = [args.iverilog, "-g2012", "-s", "tb_digital_controller",
                   "-o", str(temp / "simulation.vvp")]
        if args.ivl_base:
            command += ["-B", args.ivl_base]
        command += [str(ROOT / "digital_controller.v"), str(ROOT / "tb_digital_controller.v")]
        subprocess.run(command, cwd=temp, check=True, capture_output=True, text=True)
        sim = subprocess.run([args.vvp, str(temp / "simulation.vvp")], cwd=temp,
                             capture_output=True, text=True)
        if sim.returncode:
            raise RuntimeError(sim.stdout + sim.stderr)
    matches = re.findall(r"ROW (\d+) expected=([01]) observed=([01]) PASS", sim.stdout)
    if len(matches) != 16 or "SIMULATION PASS: 16 rows" not in sim.stdout:
        raise RuntimeError("Incomplete simulation evidence")
    normal_index = next(i for i, row in enumerate(rows)
                        if tuple(row[k] for k in FIELDS[1:5]) == ("0", "1", "1", "1"))
    normal = matches[normal_index]
    if normal[1] != normal[2]:
        raise RuntimeError("Normal case mismatch")
    results = [("T01", "Normal input (HDL, source " + rows[normal_index]["case_id"] + ")",
                normal[1], normal[2], "PASS", "validation.log")]
    extra_log = []
    for test_id, label, values, expected in [
        ("T02", "Missing input (CSV validator, synthetic)", ("0", "1", "", "1"), "missing input"),
        ("T03", "Constraint violation (CSV validator, synthetic)", ("0", "1", "2", "1"), "non-binary input")
    ]:
        try:
            check_bits(values)
            observed = "accepted"
        except ValueError as exc:
            observed = str(exc)
        status = "PASS" if observed == expected else "FAIL"
        results.append((test_id, label, expected, observed, status, "validation.log"))
        extra_log.append(f"{test_id}: {values!r} expected={expected} observed={observed} {status}")
    with (ROOT / "validation-results.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
        writer.writerows(results)
    # Omit simulator footer lines that may contain machine-specific paths.
    clean_output = "\n".join(line for line in sim.stdout.splitlines()
                             if line.startswith(("ROW ", "SIMULATION PASS:"))) + "\n"
    (ROOT / "validation.log").write_text(
        "Icarus Verilog simulation (rows in practice-data.csv order)\n" + clean_output +
        "\nCSV input validation\n" + "\n".join(extra_log) + "\n", encoding="utf-8")
    if any(row[4] != "PASS" for row in results):
        raise SystemExit(1)
    print("16 HDL rows and 3 validation cases passed")


if __name__ == "__main__":
    main()
