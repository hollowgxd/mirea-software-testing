#pragma once
#include <QtTest>
#include "calculator.h"

class TestCalculator : public QObject {
    Q_OBJECT
private slots:
    void addition();
    void subtraction();
    void multiplication();
    void division_data();
    void division();
    void divisionByZero();
};
