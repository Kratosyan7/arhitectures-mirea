/*
 * ПР 10, задание №4. Листинг 10.17 - программа на C с заведомо коротким
 * буфером (BUFFERSIZE = 10) и строкой длиннее него. Собирается с
 * -fstack-protector-all (листинг 10.18): компилятор вставляет стековую
 * канарейку, которая обнаруживает переполнение выходного буфера.
 */
#include <stdio.h>

int dummy(void)
{
    return 2;
}

int mytoupper(char *instr, char *outstr)
{
    char cur;
    char *orig_outstr = outstr;

    dummy();
    do {
        cur = *instr;
        if ((cur >= 'a') && (cur <= 'z'))
            cur = cur - ('a' - 'A');
        *outstr++ = cur;
        instr++;
    } while (cur != '\0');
    return (int)(outstr - orig_outstr);
}

#define BUFFERSIZE 10

int main(void)
{
    char *tstStr = "This is a test!";
    char outStr[BUFFERSIZE];

    mytoupper(tstStr, outStr);
    printf("Input: %s\nOutput: %s\n", tstStr, outStr);
    return 0;
}
