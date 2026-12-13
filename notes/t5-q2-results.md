# T5.Q2 results: additional RAM wait states

## Configuration

Prediction commit: 01fe98dff4ff, pushed before measurement.
Benchmark: Dhrystone, 500 passes.
Variant: Forward.
ARCH=rv32im_zicsr, CONSOLE_UART=0.
DIV_LATENCY=34, TICK_DIVISOR=1, UART_DIVIDER=16.
SYNC_READ=1.
Baseline RAM_WAIT=0; assigned RAM_WAIT=4.
Both runs use the same executable.

## Measurements

| Measurement | Baseline | RAM_WAIT=4 |
|---|---:|---:|
| Benchmark cycles | 481545 | 1447120 |
| Benchmark instret | 243020 | 243020 |
| Benchmark CPI | 1.982 | 5.955 |
| HPM cycles | 481599 | 1447250 |
| HPM instret | 243041 | 243041 |

The benchmark, HPM and whole-program intervals have different
boundaries. Their cycle and instruction counts are kept separate.

## Event comparison

| Event | Baseline | RAM_WAIT=4 | Change |
|---|---:|---:|---:|
| 1: Divider busy | 0 | 0 | +0 |
| 2: Taken branch or jump | 43509 | 43509 | +0 |
| 3: Trap taken | 0 | 0 | +0 |
| 4: Data-hazard stall | 11500 | 11500 | +0 |
| 5: Flush bubble | 87018 | 87018 | +0 |
| 6: Instruction wait | 43509 | 623176 | +579667 |
| 7: Data wait | 96503 | 482515 | +386012 |
| 8: Other | 28 | 0 | -28 |

The HPM cycle increase is exactly:

    1447250 - 481599 = 965651
    965651 = 579667 + 386012 - 28

The lost-cycle partition is:

    1447250 - 243041
      = 11500 + 87018 + 623176 + 482515
      = 1204209

## Prediction comparison

The exact data-wait prediction matches:

    (58000 baseline RAM reads + 38503 baseline RAM writes) * 5
      = 482515

Both loads and stores wait for their responses.

The throughput estimate was 1432750 cycles, with CPI near 5.90.
The measured HPM span is 1447250 cycles, 14500 cycles higher,
or approximately 1.01 percent above that estimate.

The estimate assumed approximately one discarded instruction
fetch per redirect and simplified fetch, queue and pipeline timing.
It was not an exact cycle schedule. Instruction response latency
alone therefore does not determine the complete execution time.

Event 4 remains 11500, rather than decreasing.
Event 8 changes from 28 to 0. A zero Other count does not establish
that every control stall disappeared.

The aggregate counters do not isolate a unique per-cycle cause
for the 14500-cycle estimate error. It is not attributed entirely
to one hazard, boundary effect or extra-fetch count without
additional evidence. The pushed prediction remains unchanged.

## Response timing evidence

The waveform comes from the assigned Forward RAM_WAIT=4 model.

| Access | AR handshake cycle | R handshake cycle | Latency |
|---|---:|---:|---:|
| Instruction at 0x80000bb0 | 66691 | 66696 | 5 cycles |
| Data at 0x800027e0 | 66709 | 66714 | 5 cycles |

The data response is 0x80005170, matching the retirement record.
RREADY is high on both master interfaces.

RAM_WAIT=4 adds four cycles to the registered one-cycle response.
The instruction request stream in this window also demonstrates
requests separated by five cycles.

The trace-only replay starts recording at cycle 66690 and stops
at the intentional limit of 66740 cycles. Its timeout, reported
as Error 124, is expected for this short capture.

The complete execution was checked separately.

## Correctness and evidence

The complete run passes the benchmark check and golden model:
273398 records in 1634767 cycles, exit 0.

Evidence:
- t5-q2-w4-run.txt
- t5-q2-cosim.txt
- t5-q2-w4-wave-run.txt
- t5-q2-w4-signals.vcd
- t5-q2-wave-selection.txt
- t5-q2-wave.py
- t5-q2.csv

Place the saved RAM timing screenshot in this section.
