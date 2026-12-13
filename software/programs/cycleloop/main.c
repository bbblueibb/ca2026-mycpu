// SPDX-License-Identifier: MIT
#include <stdint.h>
#include <stdio.h>

__attribute__((noinline)) static uint32_t read_loop(void)
{
    uint32_t delta;

    __asm__ volatile(
        ".option push\n"
        ".option arch, +zicsr\n"
        "li t0, 8\n"
        "nop\n"
        "nop\n"
        ".global t4_q3_loop\n"
        "t4_q3_loop:\n"
        "csrr a1, mcycle\n"
        ".global t4_q3_consumer\n"
        "t4_q3_consumer:\n"
        "addi s0, a1, 1\n"
        "addi t0, t0, -1\n"
        "nop\n"
        "nop\n"
        ".global t4_q3_branch\n"
        "t4_q3_branch:\n"
        "bnez t0, t4_q3_loop\n"
        ".global t4_q3_after_loop\n"
        "t4_q3_after_loop:\n"
        "nop\n"
        "nop\n"
        "sub %[delta], s0, a1\n"
        ".option pop\n"
        : [delta] "=r"(delta)
        :
        : "t0", "a1", "s0", "memory");
    return delta;
}

int main(void)
{
    uint32_t delta = read_loop();
    printf("cycleloop: %u\n", (unsigned) delta);
    return delta == 1u ? 0 : 1;
}
