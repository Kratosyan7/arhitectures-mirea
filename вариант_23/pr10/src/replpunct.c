/*
 * ПР 10, задание №2. Вариант 23 -> строка 11 табл. 10.1 (в таблице 12
 * вариантов, 23 - 12 = 11): входная строка "Hello, RISC-V!",
 * задача - заменить все знаки препинания на '.'.
 *
 * Знаком препинания считается то же, что и у ispunct() в локали "C":
 * любой печатный ASCII-символ, который не буква, не цифра и не пробел.
 * Это четыре непрерывных диапазона кодов:
 *     0x21..0x2F  ! " # $ % & ' ( ) * + , - . /
 *     0x3A..0x40  : ; < = > ? @
 *     0x5B..0x60  [ \ ] ^ _ `
 *     0x7B..0x7E  { | } ~
 * Пробел, управляющие символы (0x00..0x1F, 0x7F) и байты 0x80..0xFF
 * не меняются. Сама точка '.' тоже знак препинания и остаётся точкой.
 */
#include <stdio.h>

static inline int is_punct(unsigned char c)
{
    return (c >= 0x21 && c <= 0x2F) || (c >= 0x3A && c <= 0x40) ||
           (c >= 0x5B && c <= 0x60) || (c >= 0x7B && c <= 0x7E);
}

/* Копирует строку instr в outstr, заменяя знаки препинания на '.'.
 * Возвращает число записанных байт вместе с завершающим нулём. */
int my_replpunct(const char *instr, char *outstr)
{
    char *start = outstr;
    unsigned char c;

    do {
        c = (unsigned char)*instr++;
        if (is_punct(c))
            c = '.';
        *outstr++ = (char)c;
    } while (c != '\0');

    return (int)(outstr - start);
}

#ifndef NO_MAIN
const char *tstStr = "Hello, RISC-V!";
char outStr[64];

int main(void)
{
    int n = my_replpunct(tstStr, outStr);
    printf("in : %s\nout: %s\nlen: %d\n", tstStr, outStr, n);
    return 0;
}
#endif
