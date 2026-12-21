#
# ПР 10, задание №4. Листинг 10.13 - демонстрация переполнения буфера.
# Обычный путь: _start -> calltoupper -> toupper. Из-за отсутствия
# проверки длины входная строка переполняет 16-байтовый буфер и
# перезаписывает сохранённый ra адресом DownloadCreditCardNumbers,
# которая явно не вызывается, но получает управление.
#
# Адрес для перезаписи задаётся при сборке ключом -DOVERRIDE_ADDR=0x...
# (найден по objdump обычной сборки - см. листинг в отчёте).
#
#ifndef OVERRIDE_ADDR
#define OVERRIDE_ADDR 0x100e8
#endif

    .global _start

DownloadCreditCardNumbers:              # административная функция
    li   a0, 1                          # StdOut
    la   a1, getcreditcards
    li   a2, 30
    li   a7, 64                         # write
    ecall
    ret

calltoupper:
    addi sp, sp, -16
    sd   ra, 0(sp)                      # сохранить ra
    addi sp, sp, -16                    # 16 байт под outstr
    la   a0, instr
    mv   a1, sp
    call toupper
aftertoupper:
    addi sp, sp, 16
    ld   ra, 0(sp)                      # ra уже подменён переполнением
    addi sp, sp, 16
    ret

_start:
    call calltoupper
    li   a0, 0
    li   a7, 93                         # exit
    ecall

.data
instr: .ascii "This is our Test"       # 16 байт, без нулевого терминатора
    .quad OVERRIDE_ADDR                 # перезапись сохранённого ra
getcreditcards: .asciz "Downloading Credit Card Data!\n"
    .align 4
