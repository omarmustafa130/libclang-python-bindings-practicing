// Calculator program with multiple functions

#include <stdio.h>

// Basic arithmetic operations
int add(int a, int b) {
    return a + b;
}

int subtract(int a, int b) {
    return a - b;
}

int multiply(int a, int b) {
    return a * b;
}

float divide(float a, float b) {
    if (b == 0) {
        return 0;
    }
    return a / b;
}

// Helper function
void print_result(int result) {
    printf("Result: %d\n", result);
}

int main() {
    int x = 10;
    int y = 5;
    
    int sum = add(x, y);
    int diff = subtract(x, y);
    int prod = multiply(x, y);
    float quot = divide(x, y);
    
    print_result(sum);
    
    return 0;
}