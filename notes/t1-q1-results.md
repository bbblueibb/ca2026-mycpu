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
