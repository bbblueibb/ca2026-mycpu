# T5 development and initial validation

## Configuration

- Implementation: AXI4-Lite SoC using the T4 pipeline.
- Whole-model lint: Stall, Forward and EarlyBranch.
- VGA and QR checks: Forward, rv32im_zicsr.
- Generated models: DIV_LATENCY=34, TICK_DIVISOR=1,
  SYNC_READ=1, RAM_WAIT=0, UART_DIVIDER=16, no mutant.
- Scala tests use the configurations declared by their suites.
- Q1-Q3 predictions and assigned experiments have not started.

## Implementation

Completed the eleven blanks of exercises 5.1-5.4 and 5.6-5.8:
- Independent AR, AW and W handshakes in the master.
- Read and write routing, unmapped-address responses and arbitration.
- Stable synchronous-memory read data during waits and back pressure.
- VGA scan timing, pixel addressing and output alignment.
- Buffer swaps at vertical blanking, preserving a simultaneous request.

## Exercise 5.5: checker correction

The initial checker suite passed three tests and failed three.
Unexpected failures reported BVALID before both AW and W transfers.

The data counter incorrectly decremented on BVALID alone.
A valid response can remain pending while BREADY is low.
It must decrement only when BVALID and BREADY complete a transfer.

Changed the decrement condition to b_fire, retaining the nonzero
guard. No test or assertion was removed or weakened.

The checker suite then passed all six tests. The original failed
run and the successful rerun are both preserved.

## Validation

- Initial compilation passed.
- Checker: 6 tests passed.
- Seven bus unit suites: 73 tests passed.
- Five system suites: 32 tests passed.
- Total: 111 tests passed across all 13 public suites.
- No failed, canceled, ignored or pending tests in the passing runs.
- Whole-model Verilator lint: no warnings on all three variants.
- Forward VGA: vgatest and nyancat equal their golden frames.
- VGA_SHIFT=1: both frames differ, as required.
- Forward QR: all six styles decode to the repository URL and
  equal their golden frames.
- QR_MUTANT=1: all six styles fail to decode, as required.

## Missing host tool during QR validation

The first combined VGA/QR run passed VGA checks, then stopped
because uv was unavailable, with decoder exit code 127.
This was a host-tool failure before QR decoding completed.

After making uv available, check-qr passed all normal and negative
cases. No Scala source or test script was changed for this issue.

Original logs remain in build/logs. Copies in t5-validation have
only line-ending and trailing-whitespace normalization.

## Remaining work

- Capture and explain the checker correction in waveform evidence.
- Commit and push each Q1-Q3 prediction before its measured run.
- Complete program, reference-model and independent mutant checks.
- Complete ACT4, shell checks and the benchmark report.
- Prepare the English T5 HackMD with two exercise walkthroughs.

## Q1 follow-up

Prediction 4e887689784c was pushed before either T5 measurement.
All predicted HPM counts matched on Stall and Forward, including
the 1500 fewer hazard cycles on Stall.
Both complete retire logs passed the T5 golden-model comparison.
See t5-q1-results.md and t5-q1.csv for the separate measurement
intervals and results. The original prediction is unchanged.
Q2, Q3 and the remaining validation work are still pending.

## Q2 results and checker trace

The assigned Forward RAM_WAIT=4 run passed the benchmark and
golden-model checks. Data waits matched the prediction exactly.
The measured HPM span exceeded the throughput estimate by
14500 cycles, approximately 1.01 percent.

An instruction read and a data read both showed five-cycle
response latency. A separate existing checker test produced
the blocked B-response trace without changing the test.

See t5-q2-results.md and t5-checker-results.md.
Q3 and the remaining whole-system checks are still pending.

## Q3 results

Prediction 8c343f27be0e was pushed before execution.
The 64 RAM stores matched 182 window cycles and two-cycle
completion intervals. The 64 palette stores matched 246
window cycles and three-cycle completion intervals.

The complete program passed the SoC golden-model comparison.
The palette waveform confirmed the two-cycle response delay.

The prediction's READY values in the B-response cycle were
incorrect. The results explain the crossbar grant that keeps
them low when no new data-master write is offered.
The original prediction remains unchanged.

Q1-Q3 experiments are complete. The remaining whole-system
checks and the final English HackMD note are still pending.

## Final program and fault checks

The Forward model passed 24 expected-output checks,
18 rv32emu comparisons and 17 complete-program comparisons
against the SoC golden model.

Independent make test-riscv-tests invocations detected all
five listed mutants: no-decerr, ram-wstrb-reversed, vga-no-id,
uart-no-hold and sra. Each returned a nonzero make exit and
reported failed tests. Full logs and the status table are
preserved in t5-validation/.

## Final shell, architecture and benchmark checks

The shell passed with both consoles, 239 expected lines each.
Its QR pictures decoded correctly and the checked frames
matched the golden images.

The Forward ACT4 run passed all 101 tests in 10 suites.
Its summary is preserved as t5-validation/t5-act4-forward.txt.

The complete benchmark report contains 60 unique rows:
three variants, two instruction-set builds and ten workloads.
Every row exits with code 0 and satisfies the lost-cycle
partition. The report is preserved as t5-bench.csv.

The first benchmark command incorrectly set BENCH_OUT on
the multi-configuration bench target. All six runs completed,
but wrote the same output path, so the final merge failed.
Removing the command-line override restored the separate
part files and the complete report. No Makefile or hardware
source was changed. Both attempt logs are preserved.

Program checks and all five independent mutant logs are
also preserved in t5-validation/.

Q1-Q3 experiments and the required validation runs are complete.
The final English HackMD note remains to be prepared.
