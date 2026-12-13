# T4 development and baseline validation

## Configuration

- Variants: Stall, Forward, EarlyBranch.
- DIV_LATENCY=34, TICK_DIVISOR=1, UART_DIVIDER=16.
- Default memory timing: I_WAIT=0, D_WAIT=0.
- Program checks: rv32im_zicsr.
- Benchmarks: rv32i_zicsr and rv32im_zicsr on all three variants.
- Q1-Q3 predictions and assigned experiments have not started.

## Implementation

Completed exercises 4.1 through 4.8:
- Stage registers with flush priority and bubble event tags.
- Variant-specific hazard interlocks and ID forwarding.
- Redirects and flushes, including FENCE.I.
- Serialization of CSR instructions, MRET, WFI and FENCE.I.
- MEM completion, commit and precise traps.
- Interrupt deferral while a memory access or WFI waits.
- Divider cancellation and preservation of completed results.
- Fetch request accounting and old-path response dropping.

## Shared memory correction

MemoryAccess previously included enable in access. Once T4 stopped
sending an accepted request, access became false and done could
become true before its response arrived.

Access now describes the instruction's memory operation independently
of request enable. Enable gates req.valid only.

T3 completion was adjusted to preserve its previous behavior when
an early exception suppresses the memory access.

Regression results:
- T1 selected memory, CPU and halt tests: 16 passed.
- T2 selected CPU, halt and stall tests: 11 passed.
- T3 complete suite: 141 passed.

## Validation

- Initial pipeline compilation passed.
- Stage, hazard, wait-state and latency tests: 18 passed.
- Precise-trap, counter and pipe-probe tests: 11 passed.
- Co-simulation, ISA and mutant tests: 15 passed.
- Total pipeline tests: 44 passed across 10 suites.
- Each variant passed 40 rv32ui, 8 rv32um and 9 t3mi cases.
- Each variant passed 500 random programs against the golden model.
- All six combinations exercised by MutantSpec were detected.
- Verilator lint passed without warnings on all three default models.
- Expected-output checks: 22 programs passed per variant.
- rv32emu comparison: 17 user programs passed per variant.
- UART and PUTC console checks: 62 bytes echoed per mode and variant.
- Retire-log comparison: 16 programs passed per variant.
- ACT4: 101 tests passed per variant.
- Default benchmarks completed: six configurations, 60 rows.

## Missing expected-output fixtures

The first Stall program-check run passed the 20 original programs
but failed because irqdiv and perfown lacked expected.txt.

The fixed outputs were derived from the program logic. Independent
arithmetic reproduced checksum 1a634a3f and work 000000d9.
Expected files exclude timing-dependent perf lines.

After adding both files, all three variants passed their program checks.
The initial failed log is retained alongside the successful reruns.

## Warnings and evidence

Chisel W004 index-width warnings occurred in WaitStates depth-1
configurations. Their functional tests passed. The three default
generated models passed Verilator lint without warnings.

Validation logs and ACT4 summaries are in t4-validation/.
Benchmark data is in t4-bench.csv.

Use hpm_cycles and hpm_instret together when checking the HPM cycle
partition; do not mix these with counters from a different interval.

## Q1 follow-up

The initial sections above describe the baseline checkpoint.
Q1 prediction f0133190b195 was pushed before the assigned run.
The measured wait events match the prediction. Trace comparison
and disassembly explain 1500 fewer data-hazard cycles.
The assigned trace passes the golden-model comparison.
See t4-q1-results.md for the measurements and evidence.
Q2 and Q3 remain to be completed.

## Independent instruction and mutant checks

Normal make test-riscv-tests runs passed all three variants,
with 40 rv32ui, 8 rv32um and 9 t3mi cases per variant.
The three normal invocations repeated the same coverage.

Independent fault injection then covered all ten applicable
mutant/variant combinations. Every run returned make exit code 2,
reported failed tests and included the requested variant.

The matrix is:
- sra and mtip-bit5: all three variants.
- no-forward-mem: Forward and EarlyBranch.
- no-flush: Stall and Forward.

Full logs, the mutant list and t4-mutant-status.csv are preserved
in t4-validation/. Nonzero exits here are expected test failures.

## Q2 follow-up

Prediction e9092ff9103e was pushed before running loadaddr.
All three loop timing predictions matched. Waveforms confirmed
two stalled cycles in Stall and one in each forwarding variant.
All three complete retire logs passed the golden-model comparison.
The waveform extraction parser was corrected to accept signal
identifiers containing #. See t4-q2-results.md for the evidence.
Q3 remains to be completed.

## Q3 follow-up

Prediction 2e998760e96b was pushed before running cycleloop.
All variants matched 48 loop instructions in 78 cycles, CPI 1.625.
Successive counter reads differed by 10. Each consumer had two
idle cycles before retirement. Trace gaps and control logic explain
the Other and flush accounting; these are not direct event reads.
All three complete traces passed the golden-model comparison.
See t4-q3-results.md for details.

Q1-Q3 experiments are complete. Final checks with the added
programs and the English HackMD submission note remain.

## Final program checks

After adding loadaddr and cycleloop, all three variants passed
24 expected-output checks and 18 user-program comparisons
against rv32emu. The privileged cycleloop program is covered
by expected-output checks and its separate golden-model comparison.

The final check logs are preserved in t4-validation/.
Q1-Q3 experiments and validation are complete.
The English HackMD submission note remains to be prepared.
