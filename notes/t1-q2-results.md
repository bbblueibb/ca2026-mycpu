# T1 Q2: Smaller RAM results

Student ID: P76151327
Prediction commit: a5e2b7b
RAM_BYTES: 2097152
UART_DIVIDER: 16

## Prediction compared with measurement

| Item | Predicted | Observed |
|---|---|---|
| Original ELF outcome | BadAddress | BadAddress |
| Faulting PC | 0x80000194 | 0x80000194 |
| Access address | 0x803ffff4 | Reconstructed as 0x803ffff4 |
| Simulator exit code | 69 | 69 |

The failed run reported cycles=820, instret=819.
The outer make command returned 2.

## Failure evidence and explanation

The last two instruction records were:

    pc=80000190 inst=fe010113 next=80000194 rd=2 val=803fffe0 mem=- csr=- trap=- halt=0 mip=-
    pc=80000194 inst=00912a23 next=80000194 rd=0 val=00000000 mem=- csr=- trap=- halt=5 mip=-

The first record shows addi sp,sp,-32 completing with
sp=0x803fffe0. The next instruction is sw s1,20(sp), so its
effective address is 0x803fffe0 + 0x14 = 0x803ffff4.

The address is aligned but outside the RAM window
[0x80000000, 0x80200000), and outside the device windows.

DataBus takes its unmapped-address path and returns an error.
MemoryAccess reports the fault, and CPU selects BadAddress,
cause 5. The harness returns 64 + 5 = 69.

The halt record keeps next equal to the faulting PC. Its mem=-
reports no completed memory operation; the effective address
is reconstructed from the preceding sp value and the instruction.

## Correction and successful run

The experimental linker script is notes/t1-q2-link.ld.
Its functional change is RAM LENGTH = 4M to LENGTH = 2M.

A separate software build uses that script. The hardware RAM
remains 2097152 bytes, and no RTL change is made.

The rebuilt ELF reports __stack_top=0x80200000.
Its first stack-store address is consequently 0x801ffff4,
inside the smaller RAM.

Observed output:

    n=200 min=-8376441 max=8366059
    sorted=1 checksum=0xbbb77bac
    cycles=31237 instret=31237

The retire log ends with:

    end cycles=31237 instret=31237 exit=0

## Reproduction commands

Run from /home/shawn/ca2026-mycpu:

    make -C 1-single-cycle sim \
      RAM_BYTES=2097152 UART_DIVIDER=16 MUTANT= \
      ELF=/home/shawn/ca2026-mycpu/build/sw/mycpu/rv32i/quicksort.elf

The original ELF run is expected to fail with simulator exit 69.

Build the corrected ELF:

    make -C software quicksort PLATFORM=mycpu ARCH=rv32i \
      CONSOLE_UART=0 \
      BUILD=/home/shawn/ca2026-mycpu/build/ram2m \
      LDFLAGS="-march=rv32i -mabi=ilp32 -nostdlib -static -T /home/shawn/ca2026-mycpu/notes/t1-q2-link.ld -Wl,--no-warn-rwx-segments"

Run the corrected ELF:

    make -C 1-single-cycle sim \
      RAM_BYTES=2097152 UART_DIVIDER=16 MUTANT= \
      ELF=/home/shawn/ca2026-mycpu/build/ram2m/sw/mycpu/rv32i/quicksort.elf
