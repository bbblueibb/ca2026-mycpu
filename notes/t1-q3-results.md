# T1 Q3: Loop timing and counter evidence

Student ID: P76151327
Prediction commit and run HEAD: 2820848
LOOPS: 900 and 1000
RAM_BYTES: 4194304
UART_DIVIDER: 16
Console: SimCtrl

## Prediction compared with measurement

| LOOPS | Predicted cycles | Measured cycles | Predicted instret | Measured instret |
|---|---:|---:|---:|---:|
| 900 | 440183 | 440183 | 440182 | 440182 |
| 1000 | 489083 | 489083 | 489082 | 489082 |

Both runs reported check: PASS.
Both printed perf: cycles/loop 489.

Whole-program harness counts were:
- 900 loops: cycles=472539, instret=472539.
- 1000 loops: cycles=521551, instret=521551.

## Costs derived independently from the two assigned runs

Cycles per additional loop:

a = (489083 - 440183) / (1000 - 900) = 489

Fixed cost inside the cycle measurement window:

b = 440183 - 900*489 = 83

Repeating the calculation for instructions gives:

a_instret = (489082 - 440182) / 100 = 489
b_instret = 440182 - 900*489 = 82

Therefore:

perf_cycles(N) = 489*N + 83
perf_instret(N) = 489*N + 82

The printed cycles/loop uses integer division, so both
(489*N + 83)/N values truncate to 489.

These fixed costs belong to the measured region, not to
whole-program initialization and reporting.

## Why the two measurements differ by one

Source: build/logs/t1-q3-900-retire.log
Extracted evidence: notes/t1-q3-counter-evidence.txt

Record indices count instruction records starting at one.

| Counter sample | Record index | Returned value |
|---|---:|---:|
| CYCLE start | 11052 | 11051 |
| INSTRET start | 11092 | 11091 |
| CYCLE end | 451235 | 451234 |
| INSTRET end | 451274 | 451273 |

The start sampling gap is 11092 - 11052 = 40.
The end sampling gap is 451274 - 451235 = 39.

The log contains zero idle cycles. Thus these record-index
gaps also measure elapsed cycles between the sampling points.

The cycle measurement window is one cycle longer:

40 - 39 = 1

The returned values independently confirm:

451234 - 11051 = 440183 cycles
451273 - 11091 = 440182 instructions

This is a sampling-window difference, not a hardware stall.

## Reproduction

Run from /home/shawn/ca2026-mycpu.
Use loop_count=900, then repeat with loop_count=1000:

    loop_count=900
    make -C software dhrystone PLATFORM=mycpu ARCH=rv32i \
      CONSOLE_UART=0 LOOPS="$loop_count" \
      BUILD="/home/shawn/ca2026-mycpu/build/loops${loop_count}"

    make -C 1-single-cycle sim \
      RAM_BYTES=4194304 UART_DIVIDER=16 MUTANT= \
      ELF="/home/shawn/ca2026-mycpu/build/loops${loop_count}/sw/mycpu/rv32i/dhrystone.elf" \
      SIM_ARGS="+retire-log=/home/shawn/ca2026-mycpu/build/logs/t1-q3-${loop_count}-retire.log"
