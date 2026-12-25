#include "testorderservice.h"
#include "mockdatabase.h"
#include "orderservice.h"

void TestOrderService::saveSuccess() {
    MockDatabase db; OrderService service(db);
    QVERIFY(service.placeOrder(42, "Test order"));
    QCOMPARE(db.saves, 1); QCOMPARE(db.lastId, 42);
    QCOMPARE(db.lastData, QString("Test order"));
    QCOMPARE(db.orders.value(42), QString("Test order"));
}
void TestOrderService::saveFailure() {
    MockDatabase db; db.allowSave = false;
    OrderService service(db);
    QVERIFY(!service.placeOrder(7, "Rejected"));
    QCOMPARE(db.saves, 1); QCOMPARE(db.lastId, 7);
    QVERIFY(db.orders.isEmpty());
}
void TestOrderService::readExisting() {
    MockDatabase db; db.orders.insert(8, "Qt");
    OrderService service(db);
    QCOMPARE(service.getOrder(8), QString("Qt"));
    QCOMPARE(db.reads, 1); QCOMPARE(db.lastId, 8); QCOMPARE(db.saves, 0);
}
void TestOrderService::readAbsent() {
    MockDatabase db; OrderService service(db);
    QVERIFY(service.getOrder(90).isNull());
    QCOMPARE(db.reads, 1); QCOMPARE(db.lastId, 90);
}
QTEST_APPLESS_MAIN(TestOrderService)

