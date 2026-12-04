# T1: Exercise evidence and cycle walkthroughs

Student ID: P76151327
Run HEAD: 1a24ba24de6d
Configuration: RV32I, RAM_BYTES=4194304, UART_DIVIDER=16,
SimCtrl console, no mutant.

## Evidence and cycle labels

Raw excerpts:
- t1-control-evidence.txt
- t1-byte-lanes-evidence.txt

The prefixes added by grep are file line numbers, not cycle numbers.

The walkthroughs assign relative cycle labels to consecutive
instruction records. The shown ranges contain no idle lines,
and both complete runs report cycles equal to instret.

PC, next, rd, val and mem are observed trace fields.
Internal control signals and byte strobes below are inferred
from the instructions and implementation, not sampled waveforms.

## Exercise 1.4: Control transfers

### Contract

JAL and JALR transfer control unconditionally; a branch transfers
only when its condition is true. JALR clears target bit zero.
A transfer with a misaligned instruction target must report
misalignment instead of redirecting.

### Design decision

Execute selects the target from the ALU result, clearing bit zero
for JALR. It asserts redirect.valid only for a transfer whose
target is aligned.

### Run result

The jit program returned 42.
Harness counts: cycles=932, instret=932.
The make Error 42 reflects the program's expected exit value.

### Cycle walkthrough

C0 corresponds to excerpt line 45.

| Cycle | PC | Observed action and next PC |
|---|---|---|
| C0 | 80000070 | Store the generated return instruction 00008067 at 80002054; next=80000074. |
| C1 | 80000074 | Execute fence.i; next=80000078. |
| C2 | 80000078 | JALR enters 8000204c and writes ra=8000007c. |
| C3 | 8000204c | ADDI writes a0=40; next=80002050. |
| C4 | 80002050 | ADDI writes a0=42; next=80002054. |
| C5 | 80002054 | JALR through ra returns to 8000007c; rd=0, so no register changes. |
| C6 | 8000007c | Store the returned value 42 at stack address 803fffec; next=80000080. |
| C7 | 80000080 | Copy a0 to a1, giving a1=42; next=80000084. |
| C8 | 80000084 | LUI writes a0=80002000; next=80000088. |

At C2, the earlier store at 8(a5) identifies a5=8000204c.
The JALR immediate is zero, so the target is:

(0x8000204c + 0) & ~1 = 0x8000204c.

The target is aligned. The inferred Execute outputs are
target_misaligned=false, redirect.valid=true, and
redirect.bits=0x8000204c. The observed next field matches.
The link value is PC+4=0x8000007c, as recorded in ra.

At C5, ra still contains 0x8000007c. The zero-immediate JALR
therefore redirects to 0x8000007c. This address is aligned,
and the observed next field again matches the target.

The ordinary instructions between these transfers advance by
four bytes. Always selecting PC+4 would skip the generated
function at C2 and fail to produce the expected return value.

This excerpt demonstrates aligned JALR calls and returns.
Odd targets, misaligned targets and branch conditions are
covered separately by T1ExecuteSpec.

## Exercise 1.5: Alignment and byte lanes

### Contract

A byte store changes exactly one selected byte lane.
A halfword or word store must use the proper lanes and meet
its alignment requirement. Bytes outside the selected lanes
must retain their previous contents.

### Design decision

MemoryAccess derives the offset from the address's low two bits.
It selects lane strobes using the offset and access size, and
places the corresponding source bytes into the selected lanes.
The bus request uses the aligned word address.

### Run result

The sb program reported:
- sb lanes -> lw: 0xb4a39281
- sh halves -> lw: 0x87651234
- sb: PASS

Harness counts: cycles=22097, instret=22097.

### Cycle walkthrough

C0 corresponds to excerpt line 38.
The word under test starts at 0x8000232c.

| Cycle | PC | Observed action |
|---|---|---|
| C0 | 80000044 | Set sp=803fffd0. |
| C1 | 80000048 | Save s0 at stack address 803ffff8. |
| C2 | 8000004c | Clear the word at 8000232c to zero. |
| C3 | 80000050 | Set a5=ffffff81. |
| C4 | 80000054 | Store byte 81 at 8000232c. |
| C5 | 80000058 | Save ra at 803ffffc. |
| C6 | 8000005c | Save s1 at 803ffff4. |
| C7 | 80000060 | Save s2 at 803ffff0. |
| C8 | 80000064 | Save s3 at 803fffec. |
| C9 | 80000068 | Save s6 at 803fffe0. |
| C10 | 8000006c | Save s7 at 803fffdc. |
| C11 | 80000070 | Set s1=8000232c, the test word's address. |
| C12 | 80000074 | Save s4 at 803fffe8. |
| C13 | 80000078 | Save s5 at 803fffe4. |
| C14 | 8000007c | Set a5=ffffff92. |
| C15 | 80000080 | Store byte 92 at 8000232d. |
| C16 | 80000084 | Set a5=ffffffa3. |
| C17 | 80000088 | Store byte a3 at 8000232e. |
| C18 | 8000008c | Set a5=ffffffb4. |
| C19 | 80000090 | Store byte b4 at 8000232f. |
| C20 | 80000094 | Load the word at 8000232c into a1; observed value=b4a39281. |

The intervening stack stores address different words and do
not change the word under test.

### Lane selection and reconstructed word contents

The trace reports architectural byte addresses. Each narrow
store uses the same aligned bus address, 0x8000232c.

| Cycle | Byte offset | Stored byte | Inferred strobe | Reconstructed word after store |
|---|---:|---|---|---|
| C4 | 0 | 81 | 0001 | 00000081 |
| C15 | 1 | 92 | 0010 | 00009281 |
| C17 | 2 | a3 | 0100 | 00a39281 |
| C19 | 3 | b4 | 1000 | b4a39281 |

All four byte accesses are legal at their offsets, so
io.misaligned is inferred false for these instructions.

The source register contains sign-extended values such as
ffffff81, but SB writes only the low byte to its selected lane.
The other three lanes must remain unchanged.

The intermediate word images are reconstructed from the writes.
The final image is directly confirmed by the C20 load:
mem=r:8000232c:4:b4a39281.

A design that writes every lane for each SB could corrupt
neighboring bytes and fail this final readback.

This excerpt demonstrates all four byte lanes. Halfword and
alignment cases are also checked by the existing tests.

## Reproduction

Run from /home/shawn/ca2026-mycpu:

    make -C 1-single-cycle sim \
      RAM_BYTES=4194304 UART_DIVIDER=16 MUTANT= \
      ELF=/home/shawn/ca2026-mycpu/build/sw/mycpu/rv32i/jit.elf \
      SIM_ARGS="+retire-log=/home/shawn/ca2026-mycpu/build/logs/t1-evidence-jit-retire.log"

The jit run is expected to return 42.

    make -C 1-single-cycle sim \
      RAM_BYTES=4194304 UART_DIVIDER=16 MUTANT= \
      ELF=/home/shawn/ca2026-mycpu/build/sw/mycpu/rv32i/sb.elf \
      SIM_ARGS="+retire-log=/home/shawn/ca2026-mycpu/build/logs/t1-evidence-sb-retire.log"

The sb run is expected to return zero.
