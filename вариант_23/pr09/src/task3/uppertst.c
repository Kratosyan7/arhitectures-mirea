//
// Программа на C для вызова функции mytoupper на ассемблере
// (листинг 9.14 методического пособия, вариант 23)
//
#include <stdio.h>

#define MAX_BUFFSIZE 255

extern int mytoupper(const char *in, char *out);

int main()
{
    char *str = "пронин_е_а_икбо_41_25_вариант_23";
    char outBuf[MAX_BUFFSIZE];
    int len;

    len = mytoupper( str, outBuf );
    printf("Before str: %s\n", str);
    printf("After str: %s\n", outBuf);
    printf("Str len = %d\n", len);
    return(0);
}
