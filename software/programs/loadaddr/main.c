// SPDX-License-Identifier: MIT
#include <stdint.h>
#include <stdio.h>

static const uint32_t value = 7u;
static const uint32_t *const slots[3] = {0, 0, &value};

__attribute__((noinline)) static uint32_t run_loads(void)
{
    uint32_t sum;

    __asm__ volatile(
        "mv t2, %[base]\n"
        "li t0, 8\n"
        "li t1, 0\n"
        "nop\n"
        "nop\n"
        ".global t4_q2_loop\n"
        "t4_q2_loop:\n"
        "lw a1, 8(t2)\n"
        ".global t4_q2_consumer\n"
        "t4_q2_consumer:\n"
        "lw s0, 0(a1)\n"
        "nop\n"
        "nop\n"
        "add t1, t1, s0\n"
        "addi t0, t0, -1\n"
        "nop\n"
        "nop\n"
        ".global t4_q2_branch\n"
        "t4_q2_branch:\n"
        "bnez t0, t4_q2_loop\n"
        ".global t4_q2_after_loop\n"
        "t4_q2_after_loop:\n"
        "nop\n"
        "nop\n"
        "mv %[sum], t1\n"
        : [sum] "=r"(sum)
        : [base] "r"(slots)
        : "t0", "t1", "t2", "a1", "s0", "memory");
    return sum;
}

int main(void)
{
    uint32_t sum = run_loads();
    printf("loadaddr: %u\n", (unsigned) sum);
    return sum == 56u ? 0 : 1;
}
