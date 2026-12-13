# T4.Q3 results: machine cycle counter reads

## Configuration

Prediction commit: 2e998760e96b, pushed before execution.
Program: cycleloop, 8 iterations.
Assigned counter: mcycle.
ARCH=rv32im_zicsr, CONSOLE_UART=0.
DIV_LATENCY=34, TICK_DIVISOR=1, UART_DIVIDER=16.
I_WAIT=0, D_WAIT=0.

## Prediction comparison

All loop timing predictions match.

| Measurement | Stall | Forward | EarlyBranch |
|---|---:|---:|---:|
| Loop instret | 48 | 48 | 48 |
| Predicted loop cycles | 78 | 78 | 78 |
| Measured loop cycles | 78 | 78 | 78 |
| Loop CPI | 1.625 | 1.625 | 1.625 |
| First CSR retirement cycle | 63 | 49 | 44 |
| Last branch retirement cycle | 140 | 126 | 121 |
| First mcycle value | 63 | 49 | 44 |
| Last mcycle value | 133 | 119 | 114 |
| Difference between successive reads | 10 | 10 | 10 |
| Whole-program cycles | 932 | 806 | 748 |
| Whole-program instret | 487 | 487 | 487 |

Cycle indices are zero-based. The loop span includes both endpoints.
Setup, return and printing are excluded from the loop CPI.
Every version prints cycleloop: 1 and exits with code 0.

## CSR and consumer timing

Every CSR is followed by two cycles without a retirement before
the dependent ADDI commits. This occurs eight times per variant.

For the first iteration:

| Action | Stall cycle | Forward cycle | EarlyBranch cycle |
|---|---:|---:|---:|
| CSR commits in MEM | 63 | 49 | 44 |
| CSR in WB; consumer leaves ID | 64 | 50 | 45 |
| Consumer in EX | 65 | 51 | 46 |
| Consumer commits in MEM | 66 | 52 | 47 |

Retirement cycles and gaps come from the trace. Intermediate-stage
positions follow from the pipeline's stage and serialization rules.

The ADDI result equals its corresponding CSR value plus one in
every iteration. The final subtraction returns 1.

## Why forwarding does not remove these waits

Every CSR waits until older instructions have committed, then
blocks younger issue while it occupies EX or MEM.
This applies even to younger instructions without a dependency.

HazardUnit may also identify the consumer's data dependency.
However, behind_serial already blocks issue. CPU assigns a
LoadUseStall bubble only when serial_wait and behind_serial are
both false, so these serialization bubbles are classified as Other.

Once the CSR is in WB, the younger instruction can obtain its
result and leave ID. Forwarding does not bypass serialization.

## Branch overlap and cycle accounting

Between each taken branch and the next CSR retirement, every
variant has two cycles without a retirement.

Stall and Forward resolve the branch in EX. The two cycles are
flush bubbles, and the branch has committed before the next CSR
can leave ID.

EarlyBranch resolves it in ID. It has one flush bubble, but the
next CSR reaches ID while the branch is still in MEM. Waiting
for that older branch adds one serialization bubble.

| Trace-and-source classification | Stall | Forward | EarlyBranch |
|---|---:|---:|---:|
| Other after eight CSR reads | 16 | 16 | 16 |
| Other before seven later CSR reads | 0 | 0 | 7 |
| Total Other | 16 | 16 | 23 |
| Flush | 14 | 14 | 7 |
| Load-use partition cycles | 0 | 0 | 0 |

These classifications combine measured idle gaps with the control
logic. They are not direct readings of HPM event counters, which
this program does not configure or read.

    Stall and Forward: 48 + 16 + 14 = 78
    EarlyBranch:      48 + 23 +  7 = 78

The steady-state period is 10 cycles per six instructions.
The finite loop-window CPI is 78/48 = 1.625. It excludes refill
after the final, not-taken branch and the drain before the first CSR.

## Correctness and evidence

Complete retire logs agree with the golden model:
- Stall: 487 records in 932 cycles, exit 0.
- Forward: 487 records in 806 cycles, exit 0.
- EarlyBranch: 487 records in 748 cycles, exit 0.

Evidence includes t4-q3-cycles.csv, t4-q3-timing.txt,
t4-q3-evidence.txt, the three run outputs and retire logs,
and t4-q3-cosim.txt.

The pushed prediction remains unchanged.
