#pragma once
#include <QHash>
#include "idatabase.h"

class MockDatabase final : public IDatabase {
public:
    bool allowSave = true;
    int saves = 0;
    int reads = 0;
    int lastId = -1;
    QString lastData;
    QHash<int, QString> orders;
    bool saveOrder(int id, const QString &data) override {
        ++saves; lastId = id; lastData = data;
        if (allowSave) orders.insert(id, data);
        return allowSave;
    }
    QString getOrder(int id) override {
        ++reads; lastId = id;
        return orders.value(id);
    }
};
