# T5.Q3 results: palette and RAM stores

## Configuration

Prediction and program commit: 8c343f27be0e,
pushed before execution.

Program: storepair.
Variant: Forward.
ARCH=rv32im_zicsr, CONSOLE_UART=0.
DIV_LATENCY=34, TICK_DIVISOR=1, UART_DIVIDER=16.
SYNC_READ=1, RAM_WAIT=0, no mutant.

RAM destination: 0x80001d94.
Assigned device: VGA palette entry 15, address 0x2000007c.
Each loop performs 64 word stores of 0x00123456.

## Prediction comparison

| Measurement | RAM predicted | RAM measured | Palette predicted | Palette measured |
|---|---:|---:|---:|---:|
| Window instructions | 97 | 97 | 97 | 97 |
| Stores | 64 | 64 | 64 | 64 |
| Window cycles | 182 | 182 | 246 | 246 |
| Window cycles/store | 2.84375 | 2.84375 | 3.84375 | 3.84375 |
| Within-burst completion interval | 2 | 2 | 3 | 3 |

All cycle-count predictions match.
The handshake READY prediction has a separate difference
explained below.

The RAM window spans cycles 83 through 264, inclusive.
The palette window spans cycles 282 through 527, inclusive.

Both windows start with the begin-marker NOP and end with
the final branch. The end-marker NOP is excluded.
Setup, return, readback and printing are outside the windows.

Each loop has eight bursts of eight stores. The trace verifies
all 64 store addresses, sizes and values, as well as 56 adjacent
completion intervals within bursts: seven per burst.

The store interval excludes loop-boundary gaps.
The window average includes loop control and the begin marker.

## Explaining the extra cycle per palette store

A RAM store sends AW and W in cycle C and receives B in C+1.
The next store enters MEM in C+2, so completions are two
cycles apart.

A palette store passes through MemPortSlave. The shell buffers
AW and W in C, offers the request to the VGA in C+1 and
registers the device response for B in C+2.
The next store starts in C+3.

The crossbar adds no register stage to the request or response.
Its decoding and arbitration still determine which master
sees READY in a given cycle.

The palette loop therefore costs one additional cycle per store:

    246 - 182 = 64 cycles = 64 stores * 1 cycle

The timing decomposition from the pipeline and bus rules is:

    RAM:     97 instructions + 64 data waits + 21 redirect cycles
             = 182 cycles

    Palette: 97 instructions + 128 data waits + 21 redirect cycles
             = 246 cycles

The 21 redirect cycles comprise 14 flush cycles and seven
instruction-refill waits. This is derived accounting checked
against the observed spans, not direct HPM event reads.

## Palette store waveform

The first palette store uses address 0x2000007c,
WDATA=0x00123456 and WSTRB=0xf.

| Cycle | AWVALID | AWREADY | WVALID | WREADY | BVALID | BREADY |
|---|---:|---:|---:|---:|---:|---:|
| 283 | 1 | 1 | 1 | 1 | 0 | 1 |
| 284 | 0 | 0 | 0 | 0 | 0 | 1 |
| 285 | 0 | 0 | 0 | 0 | 1 | 1 |
| 286 | 1 | 1 | 1 | 1 | 0 | 1 |

The request transfers in cycle 283.
The successful B response transfers in 285, matching the
first store's retirement cycle. BRESP is 0, meaning OKAY.
The next store begins in 286.

Place the saved palette-store screenshot here.

## READY prediction correction

The pushed prediction incorrectly placed AWREADY and WREADY
at 1 in C+2. The data-master waveform shows both at 0 in
cycle 285, then at 1 with the next request in 286.

READY at this interface depends on the crossbar's routing and
grant, as well as the slave buffers.

During the B transfer, w_free is true. The arbiter chooses
w_low from !io.high.aw.valid. With no new data-master AWVALID,
the data master does not receive the write grant, so its
AWREADY and WREADY stay low.

The absence of READY with no new VALID causes no lost
transfer and adds no delay to the next store. The original
response-latency and completion-interval predictions still match.

This correction belongs to the results.
The pushed prediction remains unchanged.

## Correctness and evidence

Output:

    storepair: ram=00123456 palette=00123456

The complete run has 1324 retired instructions in 3521 cycles.
The SoC golden model agrees with every record, exit 0.

Evidence:
- t5-q3-run.txt
- t5-q3-cosim.txt
- t5-q3-retire.log
- t5-q3-cycles.csv
- t5-q3-timing.txt
- t5-q3-evidence.txt
- t5-q3-palette-window.vcd
- t5-q3-count.py
- t5-q3-wave.py
