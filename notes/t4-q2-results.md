# T4.Q2 results: dependent load addresses

## Configuration

Prediction and program commit: e9092ff9103e, pushed before execution.
Program: loadaddr, 8 iterations.
Assigned sequence: lw a1,8(t2); lw s0,0(a1).
ARCH=rv32im_zicsr, CONSOLE_UART=0.
DIV_LATENCY=34, TICK_DIVISOR=1, UART_DIVIDER=16.
I_WAIT=0, D_WAIT=0.

## Prediction comparison

All loop predictions match.

| Measurement | Stall | Forward | EarlyBranch |
|---|---:|---:|---:|
| Pair occurrences | 8 | 8 | 8 |
| Stall cycles per pair | 2 | 1 | 1 |
| Total pair stalls | 16 | 8 | 8 |
| Taken loop branches | 7 | 7 | 7 |
| Flush cycles | 14 | 14 | 7 |
| Loop instret | 72 | 72 | 72 |
| Predicted loop cycles | 102 | 94 | 87 |
| Measured loop cycles | 102 | 94 | 87 |
| First loop retirement cycle | 66 | 51 | 46 |
| Last loop retirement cycle | 167 | 144 | 132 |
| Whole-program cycles | 1035 | 894 | 828 |
| Whole-program instret | 520 | 520 | 520 |

Cycle indices are zero-based. The loop span includes both the
first load retirement and the final branch retirement.
Setup, function return and printing are outside that span.

Each version prints loadaddr: 56 and exits with code 0.
The consumer loads 7 from the address returned by the producer.

## Stall waveform walkthrough

The producer is at PC 0x80000068.
The consumer is at PC 0x8000006c.

| Cycle | Observation |
|---|---|
| 65 | Producer in EX; consumer in ID; ID_stall and loadUseStall are 1 |
| 66 | Producer in MEM; consumer still stalls in ID; EX holds a bubble |
| 67 | Producer writes back; ID can read a1; stall clears and consumer leaves ID |
| 68 | Consumer is valid in EX |
| 69 | Consumer reaches MEM and commits its load |

Without forwarding, the consumer must obtain a1 in ID.
WB writes are visible to ID in the same cycle.

## Forward and EarlyBranch waveform walkthrough

| Action | Forward cycle | EarlyBranch cycle |
|---|---:|---:|
| Producer in EX; consumer stalls in ID | 50 | 45 |
| Producer in MEM; consumer leaves ID | 51 | 46 |
| Producer in WB; consumer in EX | 52 | 47 |
| Consumer in MEM | 53 | 48 |

Load data cannot be forwarded from EX/MEM. One stall lets the
consumer enter EX when MEM/WB can supply the producer's result.

EarlyBranch uses this same rule for ordinary loads. Its early
operand requirement concerns branches and JALR.

Use each stage's valid to interpret its PC. A PC shown while valid
is 0 does not represent an instruction in that stage.
EX_next_bubble and MEM_next_bubble describe next-input decisions.

## Loop control

Two nops separate the second load from the sum instruction.
Two nops separate the counter update from the branch.
The trace confirms that these introduce no additional hazard gaps.

The seven taken branches cost two flush cycles each in Stall and
Forward, or one each in EarlyBranch. The final not-taken branch
does not flush.

## Correctness comparison

The complete traces agree with the golden model:
- Stall: 520 records, 1035 cycles, exit 0.
- Forward: 520 records, 894 cycles, exit 0.
- EarlyBranch: 520 records, 828 cycles, exit 0.

## Waveform evidence and processing

Three waveform screenshots were captured and checked. They show
two stalled ID cycles in Stall (65, 66), one in Forward (50), and
one in EarlyBranch (45). They will accompany the final HackMD note.

The selected VCD files retain original signal values and timestamps.
Their cycle signal comes from TOP.SimTop.simctrl.cycle and was
checked against the first producer's retirement cycle.

The first extraction script failed because it treated every #
as a timestamp separator, although VCD signal identifiers may
contain #. Anchoring timestamp recognition to line starts fixed
the parser. This was a post-processing correction; the original
simulation data and pushed prediction were unchanged.

Evidence includes t4-q2-cycles.csv, t4-q2-timing.txt,
t4-q2-evidence.txt, the three retire logs and window VCD files,
the run outputs, t4-q2-cosim.txt and t4-q2-wave.py.
