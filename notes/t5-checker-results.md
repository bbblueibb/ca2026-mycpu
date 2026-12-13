# Exercise 5.5: write-response accounting

## Original failure and correction

The initial AxiCheckerSpec run passed three tests and failed three.
Legal blocked B responses caused an unexpected assertion:
BVALID before both the AW and W transfers.

The original data counter decremented on BVALID alone.
It now decrements on b_fire, which requires BVALID and BREADY,
while retaining the nonzero guard.

BVALID offers a response. Only a handshake consumes it.
A pending response must therefore leave the data count unchanged.

No test or assertion was removed or weakened.
The corrected complete checker suite passed all six tests.

## Waveform evidence

The existing test case selected for waveform generation is:

    fire on a B before both the AW and the W transfer of its write

That test includes legal blocked responses as well as deliberately
illegal transactions. The selected test passed with VCD enabled.

The saved trace shows its final legal transaction:

| Time | Observation |
|---|---|
| 3.5 ns rising edge | AW and W transfer; addresses and datas become 1 |
| 6 to 8 ns | BVALID is 1 and BREADY is 0; both counts remain 1 |
| 8.5 ns rising edge | B transfers; both counts become 0 |

The interpretation uses the interval after reset.
With the original expression, datas would decrement during the
blocked response before BREADY became high.

Evidence:
- t5-validation/t5-first-checker-tests.log
- t5-validation/t5-checker-after-fix.log
- t5-validation/t5-checker-wave-tests.log
- t5-checker-backpressure.vcd

Place the saved checker screenshot in this section.
