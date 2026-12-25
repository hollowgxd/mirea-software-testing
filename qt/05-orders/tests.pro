QT += core testlib
QT -= gui
CONFIG += console testcase c++17
CONFIG -= app_bundle
TARGET = run_tests
SOURCES += testorderservice.cpp
HEADERS += idatabase.h orderservice.h mockdatabase.h testorderservice.h
