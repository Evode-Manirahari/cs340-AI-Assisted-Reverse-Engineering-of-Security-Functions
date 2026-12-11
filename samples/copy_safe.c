#include <stdio.h>
#include <string.h>

// Safe: checks the length before copying.
void copy_name(char *input) {
    char name[16];
    if (strlen(input) < 16) {
        strcpy(name, input);
        puts(name);
    }
}

int main(int argc, char *argv[]) {
    copy_name(argv[1]);
}
