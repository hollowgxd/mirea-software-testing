import logging


class TemperatureSensor:
    """Первое измерение меняет None на число; равные значения не дублируются."""
    def __init__(self, initial=None):
        self._value = initial
        self._callbacks = []

    @property
    def temperature(self):
        return self._value

    def subscribe(self, callback):
        if callback not in self._callbacks:
            self._callbacks.append(callback)

    def unsubscribe(self, callback):
        if callback in self._callbacks:
            self._callbacks.remove(callback)

    def set_temperature(self, value):
        if value == self._value:
            return
        self._value = value
        self.notify(value)

    def notify(self, value):
        # Снимок списка: отписка из обработчика не пропускает соседа.
        for callback in tuple(self._callbacks):
            try:
                callback(value)
            except Exception:
                logging.getLogger(__name__).exception("Subscriber failed")

