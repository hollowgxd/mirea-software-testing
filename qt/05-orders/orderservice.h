#pragma once
#include "idatabase.h"

class OrderService {
    IDatabase& db;
public:
    explicit OrderService(IDatabase& storage) : db(storage) {}
    bool placeOrder(int id, const QString &data) { return db.saveOrder(id, data); }
    QString getOrder(int id) { return db.getOrder(id); }
};
