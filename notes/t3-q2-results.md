# T3.Q2 results

Prediction commit: 73728a109e.
Configuration: rv32im_zicsr, DIV_LATENCY=34, UART_DIVIDER=16.
Programs: original irqtrap with PERIOD=1500, and perf.
Console uses PUTC. All cycle indices are zero-based.

## Measured counts and prediction comparison

| Measurement | Tick divisor 1 | Tick divisor 45 |
|---|---:|---:|
| irqtrap cycles | 35528 | 544008 |
| irqtrap instret | 31550 | 408076 |
| Interrupts during checksum | 6 | 0 |
| Total timer interrupts | 8 | 8 |
| First WFI waiting cycles | 1485 | 67477 |
| Second WFI waiting cycles | 1465 | 67427 |
| Completed divisions/remainders | 30 | 30 |
| Division waiting cycles | 1020 | 1020 |
| Canceled division waiting cycles | 0 | 0 |

The predicted divisor-45 counts, 544008 cycles and 408076 retired
instructions, match exactly. Both predicted WFI waits also match.

## What changes and what stays the same

irqtrap's checksum remains 88080046.
It still reports six initial ticks, two more ticks through WFI,
mie=00000000, mip.MTIP=1, no bad causes and exit code 0.

The timing-dependent line changes from six of eight interrupts
during checksum computation to zero of eight.
The first timer interrupt now occurs after checksum computation.

perf's program output and counts are unchanged:
- work: 50cc2483
- measured mcycle: 3552
- measured minstret: 1410
- event 1: 2142
- event 2: 128
- events 3 through 8: 0
- traps in the loop: 0
- whole-run cycles: 17028
- whole-run instret: 12846

Its partition remains 3552 - 1410 = 2142.
Only the CLINT timer tick rate changes; CPU instruction execution
and divider timing are unchanged.

## Timer and WFI evidence

At divisor 45 the first six interrupts occur in cycles:
67545, 135045, 202545, 270045, 337545 and 405045.

Each precedes the polling-loop instruction at PC 0x80000264.
Their spacing is 67500 cycles, or 1500 timer ticks.

| WFI | Start cycle | Retirement cycle | Waiting cycles | Following interrupt |
|---|---:|---:|---:|---:|
| First | 405518 | 472995 | 67477 | 472997 |
| Second | 473068 | 540495 | 67427 | 540497 |

MIE is clear during each WFI. WFI wakes and retires first.
The following instruction enables MIE, and the interrupt is taken
before the next instruction. This explains the two-cycle separation.

Raw records and cycle counts are preserved in t3-q2-timing.txt.

## Whole-program cycle accounting

At divisor 1:

    cycles - instret = 1020 + 2950 + 8 = 3978

At divisor 45:

    cycles - instret = 1020 + 134904 + 8 = 135932

There are no canceled division waits or other unexplained waits.

The increase in total cycles is:

    544008 - 35528 = 508480
    408076 - 31550 = 376526 additional retired instruction cycles
    134904 - 2950 = 131954 additional WFI waiting cycles
    376526 + 131954 = 508480

The first six timer events now occur while the program polls ticks.
That polling executes instructions, so it increases instret.
The total cycle count must not be estimated by multiplying the
entire divisor-1 run by 45.

## Co-simulation

All 16 selected programs pass cosim-programs with TICK_DIVISOR=45.

irqtrap has 408084 trace records: 408076 retired instructions plus
eight interrupt records. Its 135924 cycles without a record plus
those eight interrupt cycles give 135932 non-retiring cycles.

The checker is configured for the same timer divisor and uses
elapsed cycles and logged samples to check architectural effects
and interrupt decisions. Agreement does not require the timing
or interrupt positions to equal those of the divisor-1 run.
