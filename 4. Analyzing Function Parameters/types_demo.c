// Demonstrating different parameter types

#include <stdio.h>

// Simple types
void func1(int x) { }

void func2(char c, float f) { }

// Pointers
void func3(int *ptr) { }

void func4(char *str) { }

// Arrays
void func5(int arr[], int size) { }

// Const parameters
void func6(const int *ptr) { }

// Multiple pointer levels
void func7(int **matrix) { }

// Struct (forward declaration)
struct Point {
    int x;
    int y;
};

void func8(struct Point p) { }

void func9(struct Point *p) { }