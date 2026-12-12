#include <stdio.h>
#include <string.h>

// Problem: the password is written in the code.
int check_password(char *input) {
    return strcmp(input, "demo123") == 0;
}

int main(int argc, char *argv[]) {
    if (argc < 2) return 1;  // Stop if no input was given.
    printf("%d\n", check_password(argv[1]));
}
