#pragma once
#include <QtTest>
class TestOrderService : public QObject {
    Q_OBJECT
private slots:
    void saveSuccess();
    void saveFailure();
    void readExisting();
    void readAbsent();
};
