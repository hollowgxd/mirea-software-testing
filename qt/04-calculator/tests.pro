QT += core testlib
QT -= gui
CONFIG += console testcase c++17
CONFIG -= app_bundle
TARGET = run_tests
SOURCES += testcalculator.cpp
HEADERS += calculator.h testcalculator.h
