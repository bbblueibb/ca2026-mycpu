// SPDX-License-Identifier: MIT
#include <mmio.h>
#include <stdint.h>
#include <stdio.h>

#define PALETTE_ADDR (VGA_BASE + VGA_PALETTE + 15u * 4u)
#define STORE_VALUE 0x00123456u

static volatile uint32_t ram_word;

__attribute__((noinline)) static void ram_stores(void)
{
    volatile uint32_t *target = &ram_word;

    __asm__ volatile(
        "mv t2, %[target]\n"
        "li t0, 8\n"
        "li t1, 0x123456\n"
        "nop\n"
        "nop\n"
        ".global t5_q3_ram_begin\n"
        "t5_q3_ram_begin:\n"
        "nop\n"
        ".global t5_q3_ram_loop\n"
        "t5_q3_ram_loop:\n"
        "sw t1, 0(t2)\n"
        "sw t1, 0(t2)\n"
        "sw t1, 0(t2)\n"
        "sw t1, 0(t2)\n"
        "sw t1, 0(t2)\n"
        "sw t1, 0(t2)\n"
        "sw t1, 0(t2)\n"
        "sw t1, 0(t2)\n"
        "addi t0, t0, -1\n"
        "nop\n"
        "nop\n"
        ".global t5_q3_ram_branch\n"
        "t5_q3_ram_branch:\n"
        "bnez t0, t5_q3_ram_loop\n"
        ".global t5_q3_ram_end\n"
        "t5_q3_ram_end:\n"
        "nop\n"
        :
        : [target] "r"(target)
        : "t0", "t1", "t2", "memory");
}

__attribute__((noinline)) static void palette_stores(void)
{
    volatile uint32_t *target = (volatile uint32_t *) (uintptr_t) PALETTE_ADDR;

    __asm__ volatile(
        "mv t2, %[target]\n"
        "li t0, 8\n"
        "li t1, 0x123456\n"
        "nop\n"
        "nop\n"
        ".global t5_q3_palette_begin\n"
        "t5_q3_palette_begin:\n"
        "nop\n"
        ".global t5_q3_palette_loop\n"
        "t5_q3_palette_loop:\n"
        "sw t1, 0(t2)\n"
        "sw t1, 0(t2)\n"
        "sw t1, 0(t2)\n"
        "sw t1, 0(t2)\n"
        "sw t1, 0(t2)\n"
        "sw t1, 0(t2)\n"
        "sw t1, 0(t2)\n"
        "sw t1, 0(t2)\n"
        "addi t0, t0, -1\n"
        "nop\n"
        "nop\n"
        ".global t5_q3_palette_branch\n"
        "t5_q3_palette_branch:\n"
        "bnez t0, t5_q3_palette_loop\n"
        ".global t5_q3_palette_end\n"
        "t5_q3_palette_end:\n"
        "nop\n"
        :
        : [target] "r"(target)
        : "t0", "t1", "t2", "memory");
}

int main(void)
{
    ram_stores();
    palette_stores();

    uint32_t ram = ram_word;
    uint32_t palette = *(volatile uint32_t *) (uintptr_t) PALETTE_ADDR;

    printf("storepair: ram=%08x palette=%08x\n", (unsigned) ram,
           (unsigned) palette);
    return ram == STORE_VALUE && palette == STORE_VALUE ? 0 : 1;
}
