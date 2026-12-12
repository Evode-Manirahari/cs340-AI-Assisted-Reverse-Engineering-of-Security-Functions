#include <stdio.h>
#include <string.h>

// Problem: no length check before copying into 16 bytes.
void copy_name(char *input) {
    char name[16];
    strcpy(name, input);
    puts(name);
}

int main(int argc, char *argv[]) {
    if (argc < 2) return 1;  // Stop if no input was given.
    copy_name(argv[1]);
}
