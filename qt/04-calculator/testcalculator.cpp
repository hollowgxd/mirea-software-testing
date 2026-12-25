#include "testcalculator.h"

void TestCalculator::addition() {
    Calculator c;
    QCOMPARE(c.add(2, 3), 5); QCOMPARE(c.add(-1, 1), 0);
    QCOMPARE(c.add(0, 0), 0); QCOMPARE(c.add(-5, -3), -8);
}
void TestCalculator::subtraction() {
    Calculator c;
    QCOMPARE(c.subtract(1, 4), -3); QCOMPARE(c.subtract(3, -2), 5);
    QCOMPARE(c.subtract(0, 0), 0); QCOMPARE(c.subtract(10, 4), 6);
}
void TestCalculator::multiplication() {
    Calculator c;
    QCOMPARE(c.multiply(4, 3), 12); QCOMPARE(c.multiply(-4, 3), -12);
    QCOMPARE(c.multiply(-2, -3), 6); QCOMPARE(c.multiply(0, 79), 0);
}
void TestCalculator::division_data() {
    QTest::addColumn<int>("a"); QTest::addColumn<int>("b");
    QTest::addColumn<double>("expected");
    QTest::newRow("positive") << 10 << 2 << 5.0;
    QTest::newRow("zero") << 0 << 5 << 0.0;
    QTest::newRow("negative") << 7 << -2 << -3.5;
    QTest::newRow("fraction") << 1 << 3 << (1.0 / 3.0);
}
void TestCalculator::division() {
    QFETCH(int, a); QFETCH(int, b); QFETCH(double, expected);
    QCOMPARE(Calculator().divide(a, b), expected);
}
void TestCalculator::divisionByZero() {
    QVERIFY2(qIsNaN(Calculator().divide(4, 0)), "Expected NaN");
}
QTEST_APPLESS_MAIN(TestCalculator)

