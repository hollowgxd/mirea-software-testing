from unittest.mock import Mock, call
import pytest
from order_service import OrderService


@pytest.fixture
def setup():
    storage = Mock(spec_set=['save_order', 'get_order'])
    notifier = Mock(spec_set=['send'])
    events = Mock()
    events.attach_mock(storage, 'db')
    events.attach_mock(notifier, 'notice')
    return OrderService(storage, notifier), storage, notifier, events


@pytest.mark.parametrize('key,data', [
    (1, {'name':'книга', 'count':2}), (5, {}), (90, {'cost':0.01}), (1001, {'lines':[1, 2]})
], ids=['cart','empty','decimal','nested'])
def test_success(setup, key, data):
    service, db, notice, events = setup
    db.save_order.return_value = True
    assert service.place_order(key, data) is True
    db.save_order.assert_called_once_with(key, data)
    notice.send.assert_called_once_with(key, data)
    assert events.mock_calls == [call.db.save_order(key, data), call.notice.send(key, data)]


def test_rejected(setup):
    service, db, notice, _ = setup
    db.save_order.return_value = False
    assert service.place_order(2, {}) is False
    db.save_order.assert_called_once_with(2, {})
    notice.send.assert_not_called()


def test_storage_unavailable(setup):
    service, db, notice, _ = setup
    err = ConnectionError('storage unavailable')
    db.save_order.side_effect = err
    with pytest.raises(ConnectionError) as caught:
        service.place_order(3, {'sku':4})
    assert caught.value is err
    db.save_order.assert_called_once_with(3, {'sku':4})
    notice.send.assert_not_called()


@pytest.mark.parametrize('result', [None, {'sku':4}], ids=['missing','present'])
def test_read(setup, result):
    service, db, notice, _ = setup
    db.get_order.return_value = result
    assert service.get_order(4) is result
    db.get_order.assert_called_once_with(4)
    db.save_order.assert_not_called()
    notice.send.assert_not_called()


def test_notify_error_does_not_repeat_save(setup):
    service, db, notice, _ = setup
    db.save_order.return_value = True
    notice.send.side_effect = RuntimeError('notice')
    with pytest.raises(RuntimeError, match='notice'):
        service.place_order(8, {})
    db.save_order.assert_called_once_with(8, {})
    notice.send.assert_called_once_with(8, {})

