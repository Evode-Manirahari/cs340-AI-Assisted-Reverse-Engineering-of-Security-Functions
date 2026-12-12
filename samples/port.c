#include <stdio.h>
#include <stdlib.h>

// Safe: only accepts 1 to 65535.
int check_port(int port) {
    return port >= 1 && port <= 65535;
}

int main(int argc, char *argv[]) {
    if (argc < 2) return 1;  // Stop if no input was given.
    printf("%d\n", check_port(atoi(argv[1])));
}
