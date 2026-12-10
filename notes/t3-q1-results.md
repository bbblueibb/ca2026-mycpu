# T3.Q1 results

Prediction commit: 677ff1725464.
Program: irqdiv, PERIOD=1009, DIV_LATENCY=34, TICK_DIVISOR=1.
Build: rv32im_zicsr, CONSOLE_UART=0.

Source: build/logs/t3-q1-retire.log.
All cycle indices below are zero-based.
Raw excerpts are preserved in t3-q1-evidence.txt.

## Prediction comparison

The measured checksum is 1a634a3f, matching the prediction.
Six timer interrupts occurred during checksum computation.
Two more occurred after WFI wake-ups. The exit code is 0.

The checksum retired 33010 instructions and completed 3000 DIVUs,
matching the static instruction count. All six interruptions during
checksum computation canceled an active DIVU at PC 0x80000118.

## Three timer interrupts

| Interrupt | mtimecmp | Threshold cycle | Interrupt cycle | Interrupted PC | Lost waiting cycles |
|---|---:|---:|---:|---|---:|
| 1 | 1063 | 1063 | 1063 | 0x80000118 | 29 |
| 2 | 2111 | 2111 | 2111 | 0x80000118 | 34 |
| 3 | 3159 | 3159 | 3159 | 0x80000118 | 34 |

The threshold cycles are reconstructed from logged mtimecmp writes
and the tick-divisor-1 CLINT behavior. All nine logged low-half
mtime reads equal their cycle indices, and the program never writes
mtime. The first six interrupts occur in their threshold cycles.

Their records contain trap=80000007:00000000, next=80000044,
rd=0, mem=- and csr=-. The interrupt record's inst=00000000 is
a placeholder, not the encoding of the interrupted instruction.

## Division cancellation and restart: Exercise 3.9

For interrupt 1:
- Cycle 1033: instruction at 0x80000114 retires.
- Cycles 1034 through 1062: 29 cycles without a record.
- Cycle 1063: timer interrupt cancels the DIVU.
- Cycle 1131: MRET returns to 0x80000118.
- Cycles 1132 through 1165: 34 new waiting cycles.
- Cycle 1166: DIVU retires, writing a5=0x0b43201d.

The restarted division has 34 waiting cycles plus its retirement
cycle: 35 occupied cycles. It does not resume partial work.

The six canceled attempts lose 29, 34, 34, 34, 34 and 34 cycles:
199 cycles in total. The other five interruptions coincide with
the response cycle predicted by the normal 34-cycle timing.

## WFI wake-up: Exercise 3.10

The two WFIs wait 993 and 974 cycles.
They retire at cycles 138188 and 139235.
The corresponding interrupts occur at cycles 138190 and 139237.

Global MIE is clear while waiting. Each WFI wakes and retires first.
The following instruction enables MIE, and the interrupt is then
taken before the next instruction at PC 0x800002f8.

The WFI record preserves mip from before its wait, so mip=- in
that record does not mean the timer was absent at wake-up.

## Whole-program accounting

Measured cycles: 142747.
Measured instret: 37553.
Trace records: 37561, including eight interrupt records.

Completed operations: 3015 DIVUs and 15 REMUs.
Of these, 3000 DIVUs belong to checksum; 30 operations are outside it.
All 3030 completed operations have 34 waiting cycles.

    cycles - instret
      = 102000 + 1020 + 199 + 1967 + 8
      = 105194
      = 142747 - 37553

There are 105186 cycles without a trace record. Adding the eight
interrupt records, which do not retire, gives 105194.

Handler instructions and MRET retire normally. Their execution
time is already included in instret and must not be added again.
