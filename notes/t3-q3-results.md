# T3.Q3 results

Prediction commit: 592879a090df.
Base source commit: 592879a090df.
Later-freeze source commit: 8eeae66e4d8c.

Configuration: rv32im_zicsr, DIV_LATENCY=34, TICK_DIVISOR=45,
UART_DIVIDER=16, CONSOLE_UART=0.
Input seed: 123456789. Iterations: 8.

The prediction was pushed before either measurement.
The simulator stamp names Q2 because Q2 owns TICK_DIVISOR=45;
the separate Q3 prediction is preserved in the commit above.

## Measured values

| Counter | Base | Later freeze | Difference |
|---|---:|---:|---:|
| mcycle | 325 | 326 | +1 |
| minstret | 53 | 54 | +1 |
| Event 1: divider busy | 272 | 272 | 0 |
| Event 2: taken branch or jump | 9 | 9 | 0 |
| Event 3: trap taken | 0 | 0 | 0 |
| Event 4: load-use stall | 0 | 0 | 0 |
| Event 5: flush bubble | 0 | 0 | 0 |
| Event 6: I-side wait | 0 | 0 | 0 |
| Event 7: D-side wait | 0 | 0 | 0 |
| Event 8: other | 0 | 0 | 0 |

All values match the pushed prediction.
Both versions return work=000000d9 and exit code 0.

## Branch count from the disassembly

The measured region has:
- One call to work at 0x8000012c.
- Seven taken loop branches at 0x80000064.
- One return at 0x80000068.

Event 2 is therefore 1 + 7 + 1 = 9.
The initial BEQZ and the final loop BNE are not taken.
Printing happens after the counters are frozen.

## Instruction and cycle counts

The base region retires five instructions before work, 45 inside
work, and three after returning, including the freeze:

    minstret = 5 + 45 + 3 = 53
    division waiting cycles = 8 * 34 = 272
    mcycle = 53 + 272 = 325

All eight divisors are nonzero and take the normal divider path.

## Effect of moving the freeze

Base order:
- 0x80000138: CSRW mcountinhibit, s0
- 0x8000013c: NOP

Later order:
- 0x80000138: NOP
- 0x8000013c: CSRW mcountinhibit, s0

The NOP moves inside the enabled measurement interval.
It contributes one cycle and one retired instruction.
It causes no division, taken transfer, trap or waiting event.
The freeze instruction itself remains counted in both versions.

The frozen CSR reads confirm:
- Base mcycle=0x145 and minstret=0x35.
- Later mcycle=0x146 and minstret=0x36.
- Event 1 remains 0x110; event 2 remains 9.

Both partition identities hold exactly:

    325 - 53 = 272
    326 - 54 = 272

## Whole-run behavior and instruction comparison

Both whole runs take 12555 cycles and retire 11059 instructions.
The NOP exists in both versions; only its position relative to the
freeze changes. The measured interval grows by one instruction
without adding an instruction to the whole program.

Both saved ELF/trace pairs pass RetireLogCheck with --tick=45
and --stalls: 11059 records in 12555 cycles, 1496 cycles without
a record, exit code 0.

Raw outputs and boundary records are saved beside this note.
