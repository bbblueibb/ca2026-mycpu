// SPDX-License-Identifier: MIT
// quiz-arith: write the routines of Problem C of the quiz here, in RV32I
// assembly. The contracts are in quiz-arith.h; the checks in main.c say what each
// routine must compute, and `make -C <task> quiz` prints what it costs.
//
// Rules: base RV32I only (no M, no CSR, no ecall: scripts/quiz-check.py reads this
// object file); a0 and a1 carry the arguments and the results; s0 to s11 and sp
// must come back as they were; a routine may call another one of this file.
// Every routine below returns zeros, so every check fails until you replace it.
// SPDX-License-Identifier: MIT
// RV32I implementations; arguments and results follow the ilp32 ABI.
// SPDX-License-Identifier: MIT
// RV32I implementations; arguments and results follow the ilp32 ABI.

    .text

    .globl quiz_mulu
    .type quiz_mulu, @function
quiz_mulu:
    bgeu    a0, a1, .Lmulu_start
    mv      t1, a0
    mv      a0, a1
    mv      a1, t1
.Lmulu_start:
    li      t0, 0
    beqz    a1, .Lmulu_done
.Lmulu_loop:
    andi    t1, a1, 1
    beqz    t1, .Lmulu_skip
    add     t0, t0, a0
.Lmulu_skip:
    slli    a0, a0, 1
    srli    a1, a1, 1
    bnez    a1, .Lmulu_loop
.Lmulu_done:
    mv      a0, t0
    ret
    .size quiz_mulu, .-quiz_mulu

    .globl quiz_qmul15
    .type quiz_qmul15, @function
quiz_qmul15:
    xor     t4, a0, a1
    srai    t4, t4, 31
    srai    t2, a0, 31
    xor     a0, a0, t2
    sub     a0, a0, t2
    srai    t2, a1, 31
    xor     a1, a1, t2
    sub     a1, a1, t2

    li      t0, 0
    beqz    a1, .Lqmul_round
.Lqmul_loop:
    andi    t1, a1, 1
    beqz    t1, .Lqmul_skip
    add     t0, t0, a0
.Lqmul_skip:
    slli    a0, a0, 1
    srli    a1, a1, 1
    bnez    a1, .Lqmul_loop
.Lqmul_round:
    li      t2, 16384
    add     t0, t0, t2
    srli    t0, t0, 15
    xor     a0, t0, t4
    sub     a0, a0, t4
    ret
    .size quiz_qmul15, .-quiz_qmul15

    .globl quiz_udivmod
    .type quiz_udivmod, @function
quiz_udivmod:
    li      t0, 0
    bltu    a0, a1, .Ldiv_done
    li      t1, 1
    mv      t2, a1
    srli    t3, a0, 1
.Ldiv_align:
    bltu    t3, t2, .Ldiv_loop
    slli    t2, t2, 1
    slli    t1, t1, 1
    j       .Ldiv_align
.Ldiv_loop:
    bltu    a0, t2, .Ldiv_skip
    sub     a0, a0, t2
    or      t0, t0, t1
.Ldiv_skip:
    srli    t2, t2, 1
    srli    t1, t1, 1
    bnez    t1, .Ldiv_loop
.Ldiv_done:
    mv      a1, a0
    mv      a0, t0
    ret
    .size quiz_udivmod, .-quiz_udivmod

    .globl quiz_isqrt
    .type quiz_isqrt, @function
quiz_isqrt:
    li      t0, 0
    li      t1, 0x40000000
    beqz    a0, .Lsqrt_done
.Lsqrt_align:
    bgeu    a0, t1, .Lsqrt_loop
    srli    t1, t1, 2
    j       .Lsqrt_align
.Lsqrt_loop:
    add     t2, t0, t1
    srli    t0, t0, 1
    bltu    a0, t2, .Lsqrt_skip
    sub     a0, a0, t2
    add     t0, t0, t1
.Lsqrt_skip:
    srli    t1, t1, 2
    bnez    t1, .Lsqrt_loop
.Lsqrt_done:
    mv      a1, a0
    mv      a0, t0
    ret
    .size quiz_isqrt, .-quiz_isqrt

    .globl quiz_smin
    .type quiz_smin, @function
quiz_smin:
    slt     t0, a0, a1
    sub     t0, zero, t0
    xor     t1, a0, a1
    and     t1, t1, t0
    xor     a0, a1, t1
    ret
    .size quiz_smin, .-quiz_smin

    .globl quiz_clz5
    .type quiz_clz5, @function
quiz_clz5:
    li      t0, 0
    srli    t1, a0, 16
    bnez    t1, .Lclz_8
    addi    t0, t0, 16
    slli    a0, a0, 16
.Lclz_8:
    srli    t1, a0, 24
    bnez    t1, .Lclz_4
    addi    t0, t0, 8
    slli    a0, a0, 8
.Lclz_4:
    srli    t1, a0, 28
    bnez    t1, .Lclz_2
    addi    t0, t0, 4
    slli    a0, a0, 4
.Lclz_2:
    srli    t1, a0, 30
    bnez    t1, .Lclz_1
    addi    t0, t0, 2
    slli    a0, a0, 2
.Lclz_1:
    srli    t1, a0, 31
    addi    a0, t0, 1
    sub     a0, a0, t1
    ret
    .size quiz_clz5, .-quiz_clz5
