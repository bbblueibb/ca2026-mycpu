# T1 Q1: Measurements and comparisons

## First measurement: UART_DIVIDER=62

Prediction commit: a2748fa
Workload: strings with CONSOLE_UART=1

| Metric | Measured value |
|---|---:|
| cycles | 149808 |
| instret | 149808 |
| cycles - instret | 0 |
| STATUS reads reporting ready | 232 |
| STATUS reads reporting not ready | 16200 |
| TXDATA writes | 232 |

The prediction was confirmed: polling increases the instruction
count, while hardware wait cycles remain zero.

The polling loop at 0x8000133c through 0x80001354 contains seven
instructions. Each failed readiness check adds another loop:

16200 * 7 = 113400 additional instructions and cycles.

Removing these extra iterations gives:

149808 - 113400 = 36408 instructions and cycles.

Compared with the SimCtrl baseline, the remaining UART overhead is:

36408 - 33624 = 2784 instructions.

## Second measurement: UART_DIVIDER=1

Prediction commit: 3e98928

| Metric | Predicted | Measured | Difference |
|---|---:|---:|---:|
| cycles | 36408 | 36408 | 0 |
| instret | 36408 | 36408 | 0 |
| cycles - instret | 0 | 0 | 0 |

The result exactly matches the prediction derived from the first run.
Reducing the divider removes 113400 instructions and cycles, matching
16200 extra polling iterations of seven instructions each.

## Reproduction commands

Run from /home/shawn/ca2026-mycpu:

    make -C software strings PLATFORM=mycpu ARCH=rv32i \
      CONSOLE_UART=1 BUILD=/home/shawn/ca2026-mycpu/build/uart

    make -C 1-single-cycle sim UART_DIVIDER=62 MUTANT= \
      ELF=/home/shawn/ca2026-mycpu/build/uart/sw/mycpu/rv32i/strings.elf

    make -C 1-single-cycle sim UART_DIVIDER=1 MUTANT= \
      ELF=/home/shawn/ca2026-mycpu/build/uart/sw/mycpu/rv32i/strings.elf

The original runs also saved retire logs under build/logs/.

## Writing TXDATA without polling STATUS

Removing the readiness polling reduces the instructions executed
for output. However, when the transmit FIFO becomes full, the UART
holds a TXDATA write with req.ready and resp.valid low.

The processor must keep that request until the UART accepts it.
These waiting cycles retire no instruction, so cycles can exceed
instret even though every character is eventually transmitted.

Exercise 1.6 keeps the memory operation incomplete until its response.
Exercise 1.7 forwards the selected device's actual response validity.
Exercise 1.1 keeps the PC unchanged until the instruction commits.

Together with the UART's held-write behavior, these rules prevent
the processor from skipping a pending character or advancing early.
