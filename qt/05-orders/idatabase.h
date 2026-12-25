#pragma once
#include <QString>

class IDatabase {
public:
    virtual ~IDatabase() = default;
    virtual bool saveOrder(int id, const QString &data) = 0;
    virtual QString getOrder(int id) = 0;
};
