# Write Verilog

Task 2 · VLSI Design Internship · Simulated digital controller

## Design

`digital_controller.v` implements the Task 1 logic as a single registered
output. At each rising edge of `clk`, active-high synchronous `reset` clears
`output_signal`. When reset is low, enable high loads `input_a & input_b`.
Enable low loads zero. The output holds its value between rising edges.
The source CSV does not specify timing, so this follows the Task 1 timing
assumption. Initial output is unspecified until the first clock edge.

The design uses a clocked always block and nonblocking assignments.
The testbench and Python validation code are for verification only.

## Inputs and workflow

The original synthetic CSV files are preserved in `inputs/`.
The practice file has 16 records with case_id, reset, enable, input_a,
input_b and expected_output. Case IDs are text. The other fields are
unitless binary bits. The dictionary and validation template describe
the inputs and test categories.

1. Reuse the Task 1 equation `!reset & enable & input_a & input_b`.
2. Implement the registered logic in `digital_controller.v`.
3. Validate the CSV schema and binary values in `validate.py`.
4. Convert each row to a five-bit test vector in a temporary directory.
5. Compile the design and testbench with Icarus Verilog. The testbench
   checks each output after a rising edge and checks output stability
   before subsequent rising edges.
6. Save the simulator output and input-validation results in
   `validation.log` and `validation-results.csv`.

## Reproduce

Install Python 3 and Icarus Verilog (iverilog and vvp on PATH).
From this directory run:

```text
python validate.py
```

If the executables are not on PATH, pass `--iverilog PATH` and
`--vvp PATH`. An optional `--ivl-base PATH` selects Icarus's lib/ivl
directory for a relocated installation.

The recorded run used Icarus Verilog 12.0 (Windows). It passed all 16
supplied rows. The normal case uses source T08. Missing and non-binary
values are rejected by the Python CSV validator using synthetic cases.
These two cases test input handling and are not HDL simulation cases.
The script regenerates the results CSV and log on a successful run.

## Limitations

The HDL interface accepts one bit per input. The CSV validator rejects
missing and non-binary values before simulation. The design has not been
run through a synthesis tool or physical timing analysis. Clock frequency,
setup and hold requirements are unspecified. All inputs are fictional.
