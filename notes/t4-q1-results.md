# T4.Q1 results: RAM wait states

## Configuration and prediction

- Implementation baseline: f7ccabb4bd53.
- Prediction commit: f0133190b195, pushed before the assigned run.
- Variant: Stall.
- ARCH=rv32im_zicsr.
- DIV_LATENCY=34, TICK_DIVISOR=1, UART_DIVIDER=16.
- Assigned I_WAIT=2, D_WAIT=4; baseline waits are both 0.
- Fetch depth: 4.
- Workload: Dhrystone, 500 passes.

## Benchmark result

| Measurement | Baseline | Assigned waits |
|---|---:|---:|
| Benchmark cycles | 449539 | 921057 |
| Benchmark instret | 243020 | 243020 |
| Benchmark CPI | 1.850 | 3.790 |
| DMIPS/MHz x 1000 | 633 | 308 |

Benchmark cycles increased by 471518. The retired instruction
count of the benchmark region stayed unchanged.

## HPM prediction comparison

| Measurement | Baseline | Prediction | Measured |
|---|---:|---:|---:|
| hpm_cycles | 449587 | 922617 | 921117 |
| hpm_instret | 243041 | 243041 | 243041 |
| Event 1: divider busy | 0 | 0 | 0 |
| Event 2: taken branch or jump | 43509 | 43509 | 43509 |
| Event 3: trap taken | 0 | 0 | 0 |
| Event 4: data-hazard stall | 119500 | 119500 | 118000 |
| Event 5: flush bubble | 87018 | 87018 | 87018 |
| Event 6: instruction wait | 0 | 87018 | 87018 |
| Event 7: data wait | 0 | 386012 | 386012 |
| Event 8: other | 28 | 28 | 28 |

Both wait-event predictions match exactly:

    hpm7 = (58000 RAM reads + 38503 RAM writes) * 4
         = 386012

    hpm6 = 43509 redirects * 2
         = 87018

The original assumption that event 4 would remain unchanged was
wrong. Event 4 decreased by 1500 cycles, explaining the entire
difference between predicted and measured hpm_cycles.

## Explaining the 1500-cycle difference

The two traces have the same 243041 instruction records in the
HPM interval, with matching PCs, instructions and memory access
kinds, addresses and sizes.

After subtracting the expected additional RAM and redirect waits,
only three instruction locations have a residual difference.
Each appears 500 times and saves one additional cycle:

| Consumer PC | Occurrences | Residual per occurrence | Total |
|---|---:|---:|---:|
| 0x80000690 | 500 | -1 | -500 |
| 0x8000046c | 500 | -1 | -500 |
| 0x80000758 | 500 | -1 | -500 |

The disassembly shows:

    0x80000688: lw a5,0(s0)
    0x8000068c: sw a4,12(s0)
    0x80000690: sw a5,0(a5)

    0x80000464: lw a4,0(a2)
    0x80000468: lw a1,-2020(gp)
    0x8000046c: sw a4,0(a0)

    0x80000750: lw a2,0(s0)
    0x80000754: lw s0,24(sp)
    0x80000758: lw a0,12(a2)

Each consumer depends on a load two instructions earlier, with
another memory operation between them.

With zero data waits, a data-hazard bubble reaches MEM and costs
one additional cycle. With data waits, the intervening memory
operation holds MEM while the earlier load writes back. The
consumer can become ready while MEM is still occupied, so that
bubble does not add another lost commit cycle.

At each listed consumer, the preceding trace gap changes from
1 to 4 cycles, rather than the naively predicted 1 + 4 = 5.

Event 4 counts lost cycles when its bubbles reach MEM. It is not
simply the number of cycles in which ID asserts a hazard stall.
Memory-service delays and hazard penalties are not independent.

Therefore:

    measured increase = 386012 + 87018 - 1500
                      = 471530 HPM cycles

    449587 + 471530 = 921117

## Fetch depth

For this instruction port, which accepts one request per cycle,
a request in cycle t responds in t + I_WAIT. Its response enters
the queue, ID consumes it in t + I_WAIT + 1, and the released
capacity is visible to request generation in t + I_WAIT + 2.

Thus depth >= I_WAIT + 2 is needed for sustained straight-line
fetching at one instruction per cycle with this implementation.

The current depth 4 is sufficient for I_WAIT=2. Measured hpm6
equals the predicted redirect refill cost exactly, with no
additional capacity-induced wait contribution in this workload.

## Cycle partition and measurement boundaries

The measured partition is exact:

    921117 - 243041
      = 0 + 118000 + 87018 + 87018 + 386012 + 28
      = 678076

Events 2 and 3 are not extra terms in the partition.

The benchmark and HPM intervals have different boundaries:
- Baseline: HPM cycles exceed benchmark cycles by 48.
- Assigned waits: HPM cycles exceed benchmark cycles by 60.

Their cycle increases therefore differ by 12. The measured
benchmark CPI uses 921057 / 243020, not the HPM interval counts.

## Correctness and evidence

Dhrystone reports check: PASS. The assigned whole-run retire log
agrees with the golden model: 273369 records in 1023706 cycles,
750337 cycles without a record, exit 0.

Evidence:
- t4-q1-baseline-counts.txt
- t4-q1-baseline-run.txt
- t4-q1.csv
- t4-q1-i2-d4-bench.txt
- t4-q1-i2-d4-run.txt
- t4-q1-gap-comparison.txt
- t4-q1-hazard-disassembly.txt
- t4-q1-cosim.txt

The pushed prediction is retained unchanged.
