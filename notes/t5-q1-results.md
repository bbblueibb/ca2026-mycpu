# T5.Q1 results: the cost of the system bus

## Configuration and prediction

Implementation commit: b8bd86083772.
Prediction commit: 4e887689784c1c325bec968d2b273195f707335b,
pushed before either T5 measurement.

Benchmark: Dhrystone, 500 passes.
Assigned variant: Stall. Additional variant: Forward.
ARCH=rv32im_zicsr, CONSOLE_UART=0.
DIV_LATENCY=34, TICK_DIVISOR=1, UART_DIVIDER=16.
T4: I_WAIT=0, D_WAIT=0.
T5: SYNC_READ=1, RAM_WAIT=0.

Both tasks used the same Dhrystone executable.

## Prediction comparison

Every predicted HPM value matches.

| Measurement | Stall predicted | Stall measured | Forward predicted | Forward measured |
|---|---:|---:|---:|---:|
| HPM cycles | 588099 | 588099 | 481599 | 481599 |
| HPM instret | 243041 | 243041 | 243041 | 243041 |
| Event 1: divider busy | 0 | 0 | 0 | 0 |
| Event 2: taken branch or jump | 43509 | 43509 | 43509 | 43509 |
| Event 3: trap taken | 0 | 0 | 0 | 0 |
| Event 4: data-hazard stall | 118000 | 118000 | 11500 | 11500 |
| Event 5: flush bubble | 87018 | 87018 | 87018 | 87018 |
| Event 6: instruction wait | 43509 | 43509 | 43509 | 43509 |
| Event 7: data wait | 96503 | 96503 | 96503 | 96503 |
| Event 8: other | 28 | 28 | 28 | 28 |

## Explaining the bus cost

Both baseline traces contain 58000 RAM reads, 38503 RAM writes
and 43509 redirects in the HPM interval.

Each RAM access now waits one cycle for its registered response:

    hpm7 = (58000 + 38503) * 1 = 96503

Each redirect adds one instruction-refill cycle:

    hpm6 = 43509 * 1 = 43509

The master accepts a new request when the preceding response
arrives. Straight-line instruction throughput therefore does not
require one extra wait for every retired instruction.

Stall's event 4 decreases from 119500 to 118000, matching the
predicted 1500-cycle overlap. The prediction explains the three
load / intervening memory access / dependent consumer sequences.

The intervening memory access holds MEM while the earlier load
writes back, allowing the consumer to become ready without adding
the previous extra hazard bubble at commit. Forward's event 4
remains 11500.

The measured HPM increases are:

    Stall:   588099 - 449587 = 138512
           = 96503 + 43509 - 1500

    Forward: 481599 - 341587 = 140012
           = 96503 + 43509

## Exact cycle partition

    Stall:
    588099 - 243041
      = 118000 + 87018 + 43509 + 96503 + 28
      = 345058

    Forward:
    481599 - 243041
      = 11500 + 87018 + 43509 + 96503 + 28
      = 238558

Events 2 and 3 are occurrence counts, not extra partition terms.

## Benchmark interval

| Variant | T4 cycles | T5 cycles | Instret in each | T4 CPI | T5 CPI |
|---|---:|---:|---:|---:|---:|
| Stall | 449539 | 588045 | 243020 | 1.850 | 2.420 |
| Forward | 341539 | 481545 | 243020 | 1.405 | 1.982 |

The benchmark-cycle increases are 138506 and 140006.
Each is six cycles smaller than its HPM increase.

The HPM interval exceeds the benchmark interval by 48 cycles on
T4 and by 54 cycles on T5. These boundary differences explain the
six-cycle difference between the two increases.

Benchmark CPI uses benchmark cycles and instret, not HPM counts.

## Complete-run correctness

Both versions print check: PASS and exit 0.
The T5 golden model replays the boot ROM and the complete program.

| Variant | Records | Cycles | Cycles without a record | Exit |
|---|---:|---:|---:|---:|
| Stall | 273354 | 661666 | 388312 | 0 |
| Forward | 273310 | 546127 | 272817 | 0 |

These complete-run figures include boot, setup and printing.
They are separate from the benchmark and HPM intervals.

## Evidence

- t5-q1.md: unchanged pushed prediction.
- t5-q1-count-t4.py: baseline analysis script.
- t5-q1-t4-counts.csv and t5-q1-t4-counts.txt: baseline counts.
- t5-q1-Stall-run.txt and t5-q1-Forward-run.txt: measured runs.
- t5-q1-cosim.txt: complete golden-model comparison output.
- t5-q1.csv: two-row summary parsed from simulator output.

The large original retire logs remain in build/logs and can be
reproduced with the recorded configuration and executable.
The full make bench report remains a separate pending check.
