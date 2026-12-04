// SPDX-License-Identifier: MIT
// quiz-nn: write the routines of Problem E of the quiz here, in RV32I assembly.
// The contracts are in quiz-nn.h; the checks in main.c say what each routine
// must compute, and `make -C <task> quiz` prints what it costs.
//
// Rules: base RV32I only (no M, no CSR, no ecall: scripts/quiz-check.py reads this
// object file); a0 and a1 carry the arguments and the results; s0 to s11 and sp
// must come back as they were; a routine may call another one of this file.
// quiz_states (the array of states) is defined by main.c: use
// lui/addi with %hi(quiz_states) and %lo(quiz_states). The tables of the network
// come in through the pointer in a1 of quiz_net.
// Every routine below returns zeros, so every check fails until you replace it.

// SPDX-License-Identifier: MIT
// RV32I implementations; arguments and results follow the ilp32 ABI.

    .text

    .globl quiz_rank
    .type quiz_rank, @function
quiz_rank:
    slli    t0, a0, 1
    add     t0, t0, a0
    slli    t1, a0, 4
    add     t0, t0, t1
    slli    t1, t0, 6
    sub     a0, t1, t0
    add     a0, a0, a1
    ret
    .size quiz_rank, .-quiz_rank

    .globl quiz_slot
    .type quiz_slot, @function
quiz_slot:
    slli    t0, a0, 7
    slli    a0, a0, 1
    add     a0, a0, t0
    lui     t1, %hi(quiz_states)
    addi    t1, t1, %lo(quiz_states)
    add     a0, a0, t1
    ret
    .size quiz_slot, .-quiz_slot

    .globl quiz_state_copy
    .type quiz_state_copy, @function
quiz_state_copy:
    slli    t0, a0, 7
    slli    t2, a0, 1
    add     t0, t0, t2

    slli    t1, a1, 7
    slli    t2, a1, 1
    add     t1, t1, t2

    lui     t2, %hi(quiz_states)
    addi    t2, t2, %lo(quiz_states)
    add     t0, t0, t2
    add     t1, t1, t2

    .set .Lcopy_offset, 0
    .rept 32
    lw      t3, .Lcopy_offset(t1)
    sw      t3, .Lcopy_offset(t0)
    .set .Lcopy_offset, .Lcopy_offset + 4
    .endr

    lhu     t3, 128(t1)
    sh      t3, 128(t0)
    ret
    .size quiz_state_copy, .-quiz_state_copy

    .globl quiz_mul16
    .type quiz_mul16, @function
quiz_mul16:
    srai    t0, a1, 31
    xor     a1, a1, t0
    sub     a1, a1, t0
    xor     a0, a0, t0
    sub     a0, a0, t0

    li      t0, 0
    beqz    a1, .Lmul16_done
.Lmul16_loop:
    andi    t1, a1, 1
    beqz    t1, .Lmul16_skip
    add     t0, t0, a0
.Lmul16_skip:
    slli    a0, a0, 1
    srli    a1, a1, 1
    bnez    a1, .Lmul16_loop
.Lmul16_done:
    mv      a0, t0
    ret
    .size quiz_mul16, .-quiz_mul16

    .globl quiz_net
    .type quiz_net, @function
quiz_net:
    addi    sp, sp, -32
    sw      ra, 28(sp)
    sw      s0, 24(sp)
    sw      s1, 20(sp)
    sw      s2, 16(sp)
    sw      s3, 12(sp)
    sw      s4, 8(sp)
    sw      s5, 4(sp)

    mv      s0, a0
    mv      s1, a1
    addi    s2, a1, 50
    lh      t0, 48(a1)
    slli    s3, t0, 12
    li      s4, 8

.Lnet_loop:
    lh      a0, 0(s1)
    mv      a1, s0
    call    quiz_mul16
    srai    a0, a0, 12
    lh      t0, 16(s1)
    add     t0, a0, t0
    li      t1, 16384
    add     t0, t0, t1

    bge     t0, zero, .Lnet_nonnegative
    li      t0, 0
    j       .Lnet_clamped

.Lnet_nonnegative:
    li      t1, 32767
    bge     t1, t0, .Lnet_clamped
    mv      t0, t1

.Lnet_clamped:
    srli    t1, t0, 10
    slli    t1, t1, 1
    add     t1, s2, t1
    lh      s5, 0(t1)
    lh      a0, 2(t1)
    sub     a0, a0, s5
    andi    a1, t0, 1023
    call    quiz_mul16
    srai    a1, a0, 10
    add     a1, a1, s5

    lh      a0, 32(s1)
    call    quiz_mul16
    add     s3, s3, a0
    addi    s1, s1, 2
    addi    s4, s4, -1
    bnez    s4, .Lnet_loop

    srai    a0, s3, 12
    lw      s5, 4(sp)
    lw      s4, 8(sp)
    lw      s3, 12(sp)
    lw      s2, 16(sp)
    lw      s1, 20(sp)
    lw      s0, 24(sp)
    lw      ra, 28(sp)
    addi    sp, sp, 32
    ret
    .size quiz_net, .-quiz_net

    .globl quiz_dfs
    .type quiz_dfs, @function
quiz_dfs:
    beqz    a0, .Ldfs_base

    addi    sp, sp, -16
    sw      ra, 12(sp)
    xor     t0, a0, a1
    sw      t0, 0(sp)

    addi    a0, a0, -1
    call    quiz_dfs

    lw      t0, 0(sp)
    add     a0, a0, t0
    lw      ra, 12(sp)
    addi    sp, sp, 16
    ret

.Ldfs_base:
    mv      a0, a1
    ret
    .size quiz_dfs, .-quiz_dfs
