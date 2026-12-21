/*
 * ПР 10, задание №3 (вариант 23). Функция my_replpunct, восстановленная
 * декомпилятором Ghidra 11.4.2 из бинарника replpunct_O2
 * (полный вывод - ghidra_decompiled.txt).
 *
 * Что пришлось поправить, чтобы код собрался:
 *  - удалена строка "gp = &__global_pointer_;" - это настройка регистра
 *    gp из стартового кода, к логике функции отношения не имеет;
 *  - тип byte заменён на unsigned char (byte - тип Ghidra, в C его нет);
 *  - добавлены main и проверка на всех байтах 1..255.
 * Тело функции оставлено как выдала Ghidra, включая goto и битовую маску
 * 0xfc000000fe007fff, в которую компилятор свернул три диапазона кодов.
 */
#include <ctype.h>
#include <stdio.h>

typedef unsigned char byte;

long my_replpunct(byte *param_1, byte *param_2)
{
    byte bVar1;
    byte *pbVar2;

    pbVar2 = param_2;
    do {
        while (1) {
            bVar1 = *param_1;
            param_1 = param_1 + 1;
            if (((long)(int)(bVar1 - 0x21) & 0xffU) < 0x40) break;
            if ((byte)(bVar1 + 0x85) < 4) goto LAB_00010692;
            *pbVar2 = bVar1;
            pbVar2 = pbVar2 + 1;
            if (bVar1 == 0) {
                return (long)((int)(long)pbVar2 - (int)(long)param_2);
            }
        }
        if ((0xfc000000fe007fffUL >> ((long)(int)(bVar1 - 0x21) & 0x3fU) & 1) == 0) {
            *pbVar2 = bVar1;
            pbVar2 = pbVar2 + 1;
        }
        else {
LAB_00010692:
            *pbVar2 = 0x2e;
            pbVar2 = pbVar2 + 1;
        }
    } while (1);
}

int main(void)
{
    char *tstStr = "Hello, RISC-V!";
    char outStr[64];
    long n = my_replpunct((byte *)tstStr, (byte *)outStr);
    printf("in : %s\nout: %s\nlen: %ld\n", tstStr, outStr, n);

    int ok = 0;
    for (int c = 1; c < 256; c++) {
        byte s[2] = { (byte)c, 0 }, r[2] = { 0x55, 0x55 };
        my_replpunct(s, r);
        ok += (r[0] == (ispunct(c) ? '.' : c) && r[1] == 0);
    }
    printf("ispunct check: %d/255\n", ok);
    return 0;
}
