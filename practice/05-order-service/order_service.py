class OrderService:
    def __init__(self, storage, notifier):
        self.storage = storage
        self.notifier = notifier

    def place_order(self, order_id, data):
        if not self.storage.save_order(order_id, data):
            return False
        self.notifier.send(order_id, data)
        return True

    def get_order(self, order_id):
        return self.storage.get_order(order_id)

