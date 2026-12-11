#include <stdio.h>

// Not a security function.
int add(int a, int b) {
    return a + b;
}

int main(void) {
    printf("%d\n", add(2, 3));
}
