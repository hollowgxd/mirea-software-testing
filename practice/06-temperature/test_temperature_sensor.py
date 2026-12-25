from unittest.mock import Mock
import pytest
from temperature_sensor import TemperatureSensor


@pytest.fixture
def sensor():
    obj = TemperatureSensor()
    obj.set_temperature(20)
    return obj


def test_initial():
    assert TemperatureSensor().temperature is None


@pytest.mark.parametrize('next_value', [-40, 0, 20.25, 30, 100])
def test_change(sensor, next_value):
    callback = Mock()
    sensor.subscribe(callback)
    sensor.set_temperature(next_value)
    callback.assert_called_once_with(next_value)
    assert sensor.temperature == next_value


def test_no_change(sensor):
    spy = Mock()
    sensor.subscribe(spy)
    sensor.set_temperature(20.0)
    spy.assert_not_called()


def test_many(sensor):
    spies = [Mock() for _ in range(3)]
    for fn in spies:
        sensor.subscribe(fn)
    sensor.set_temperature(10)
    for fn in spies:
        fn.assert_called_once_with(10)


def test_unsubscribe_twice_and_unknown(sensor):
    a, b = Mock(), Mock()
    sensor.subscribe(a)
    sensor.subscribe(b)
    sensor.unsubscribe(a)
    sensor.unsubscribe(a)
    sensor.unsubscribe(Mock())
    sensor.set_temperature(24)
    a.assert_not_called()
    b.assert_called_once_with(24)


def test_error_isolated(sensor, caplog):
    bad, good = Mock(side_effect=RuntimeError('test')), Mock()
    sensor.subscribe(bad)
    sensor.subscribe(good)
    sensor.set_temperature(25)
    bad.assert_called_once_with(25)
    good.assert_called_once_with(25)
    assert 'Subscriber failed' in caplog.text


def test_duplicate_subscription(sensor):
    callback = Mock()
    sensor.subscribe(callback)
    sensor.subscribe(callback)
    sensor.set_temperature(26)
    callback.assert_called_once_with(26)


def test_unsubscribe_during_notification(sensor):
    seen = []
    def once(value):
        sensor.unsubscribe(once)
        seen.append(value)
    sensor.subscribe(once)
    sensor.subscribe(lambda value: seen.append(-value))
    sensor.set_temperature(3)
    sensor.set_temperature(4)
    assert seen == [3, -3, -4]

