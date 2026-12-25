#pragma once
#include <limits>

class Calculator {
public:
    int add(int a, int b) const { return a + b; }
    int subtract(int a, int b) const { return a - b; }
    int multiply(int a, int b) const { return a * b; }
    double divide(int a, int b) const {
        return b == 0 ? std::numeric_limits<double>::quiet_NaN() : double(a) / b;
    }
};

