import os
from unittest.mock import Mock
import pytest
from app.main import app, rates, external_rate

BOOK = dict(name='Мир', price=25, copies=3)


def test_health(client):
    r = client.get('/health')
    assert r.status_code == 200 and r.json() == {'status':'ok'}


def test_login(client):
    r = client.post('/auth/login', json=dict(username='admin', password=os.environ['BOOK_ADMIN_PASSWORD']))
    assert r.status_code == 200
    assert r.json()['access_token'] and r.json()['token_type'] == 'bearer'


def test_wrong_login(client):
    assert client.post('/auth/login', json=dict(username='viewer', password='wrong')).status_code == 401


def test_no_token(client):
    assert client.get('/books').status_code == 401


def test_invalid_token(client):
    assert client.get('/books', headers={'Authorization':'Bearer invalid'}).status_code == 401


@pytest.mark.parametrize('method,path', [
    ('POST','/books'),('PUT','/books/1'),('PATCH','/books/1'),
    ('DELETE','/books/1'),('POST','/books/1/copies')
], ids=['create','replace','patch','delete','balance'])
def test_read_only(client, viewer_headers, make_item, method, path):
    initial = make_item()
    r = client.request(method, path, headers=viewer_headers,
                       json={'delta':1} if path.endswith('copies') else BOOK)
    assert r.status_code == 403
    assert client.get('/books/1', headers=viewer_headers).json() == initial


def test_create(client, admin_headers):
    r = client.post('/books', json={'name':' Море ', 'price':10}, headers=admin_headers)
    assert r.status_code == 201 and r.json() == {'id':1,'name':'Море','price':10,'copies':0}


def test_get(client, viewer_headers, make_item):
    row = make_item()
    assert client.get('/books/1', headers=viewer_headers).json() == row


def test_list(client, viewer_headers, make_item):
    rows = [make_item(n) for n in ('Б', 'А')]
    assert client.get('/books',headers=viewer_headers).json() == rows


def test_replace(client, admin_headers, make_item):
    make_item()
    r = client.put('/books/1', json=BOOK, headers=admin_headers)
    assert r.status_code == 200 and r.json() == {**BOOK,'id':1}


def test_full_put_required(client, admin_headers, make_item):
    make_item()
    assert client.put('/books/1',json={'price':1},headers=admin_headers).status_code == 422


def test_patch(client, admin_headers, make_item):
    old = make_item()
    r = client.patch('/books/1',json={'price':50},headers=admin_headers)
    assert r.status_code == 200 and r.json() == {**old, 'price':50}


def test_delete(client, admin_headers, make_item):
    make_item()
    r = client.delete('/books/1',headers=admin_headers)
    assert r.status_code == 204 and not r.content
    assert client.get('/books/1',headers=admin_headers).status_code == 404


def test_id_not_reused(client, admin_headers, make_item):
    make_item('A')
    before = make_item('B')
    client.delete('/books/1', headers=admin_headers)
    assert make_item('C')['id'] > before['id']
    assert client.get('/books/2',headers=admin_headers).json() == before


@pytest.mark.parametrize('method', ['GET','PUT','PATCH','DELETE'], ids=['read','replace','patch','delete'])
def test_absent(client, admin_headers, method):
    assert client.request(method,'/books/123',headers=admin_headers,json=BOOK).status_code == 404


@pytest.mark.parametrize('fields', [
    {'name':''}, {'name':' '*3}, {'name':'а'*101}, {'price':0}, {'price':-1},
    {'copies':-1}, {'copies':51}, {'copies':1.2}, {'copies':True}, {'cost':10}, {'price':'8'}
],ids=['empty','spaces','too-long','zero','negative','below','above','fraction','bool','extra','string'])
def test_invalid_create(client, admin_headers,fields):
    r = client.post('/books',headers=admin_headers,json={**BOOK,**fields})
    assert r.status_code == 422
    assert client.get('/books',headers=admin_headers).json() == []


@pytest.mark.parametrize('data',[{}, {'price':None}])
def test_bad_patch(client,admin_headers,make_item,data):
    make_item()
    assert client.patch('/books/1',json=data,headers=admin_headers).status_code == 422


def test_duplicate(client,admin_headers,make_item):
    make_item(**BOOK)
    assert client.post('/books',json=BOOK,headers=admin_headers).status_code == 409


def test_duplicate_patch(client,admin_headers,make_item):
    make_item('A')
    old = make_item('B')
    assert client.patch('/books/2',json={'name':'A'},headers=admin_headers).status_code == 409
    assert client.get('/books/2',headers=admin_headers).json() == old


@pytest.mark.parametrize('delta,expected',[(1,3),(48,50),(-1,1),(-2,0)],
                         ids=['return','upper','borrow','lower'])
def test_adjust(client, admin_headers, make_item, delta, expected):
    make_item()
    r = client.post('/books/1/copies',json={'delta':delta},headers=admin_headers)
    assert r.status_code == 200 and r.json()['copies'] == expected


@pytest.mark.parametrize('delta',[-3,49],ids=['underflow','overflow'])
def test_adjust_rejected(client,admin_headers,make_item,delta):
    item = make_item()
    r = client.post('/books/1/copies',json={'delta':delta},headers=admin_headers)
    assert r.status_code == 409
    assert client.get('/books/1',headers=admin_headers).json() == item


def test_no_change(client,admin_headers,make_item):
    make_item()
    assert client.post('/books/1/copies',json={'delta':0},headers=admin_headers).status_code == 422


def test_missing_counter(client,admin_headers):
    assert client.post('/books/77/copies',json={'delta':1},headers=admin_headers).status_code == 404


def test_search(client,viewer_headers,make_item):
    match = make_item('Мой Кот')
    make_item('Пёс')
    assert client.get('/books',params={'q':'коТ'},headers=viewer_headers).json() == [match]


def test_prices(client,viewer_headers,make_item):
    rows = [make_item(str(i),price=i) for i in [3,5,8,9]]
    assert client.get('/books?min_price=5&max_price=8',headers=viewer_headers).json() == rows[1:3]


def test_pagination(client,viewer_headers,make_item):
    rows=[make_item(str(i)) for i in range(12)]
    assert client.get('/books?limit=2&offset=2',headers=viewer_headers).json() == rows[2:4]
    assert client.get('/books',headers=viewer_headers).json() == rows[:10]


@pytest.mark.parametrize('query',['limit=0','limit=101','offset=-1','min_price=6&max_price=2'],
                         ids=['small','large','offset','reversed'])
def test_bad_filters(client,viewer_headers,query):
    assert client.get('/books?'+query,headers=viewer_headers).status_code == 422


@pytest.mark.parametrize('currency,rate',[('USD',.012), ('EUR',.011)])
def test_rate(client, viewer_headers, make_item, currency, rate):
    make_item(price=200)
    provider = Mock(return_value=rate)
    app.dependency_overrides[rates] = lambda: provider
    r = client.get('/books/1/price?currency='+currency,headers=viewer_headers)
    assert r.status_code == 200 and r.json() == {'currency':currency,'price':round(200*rate,2)}
    provider.assert_called_once_with(currency)


def test_no_provider(client,viewer_headers,make_item):
    make_item()
    assert client.get('/books/1/price?currency=USD',headers=viewer_headers).status_code == 502


def test_provider_timeout(client,viewer_headers,make_item):
    make_item()
    app.dependency_overrides[rates] = lambda: Mock(side_effect=TimeoutError)
    assert client.get('/books/1/price?currency=EUR',headers=viewer_headers).status_code == 502


def test_bad_currency(client,viewer_headers,make_item):
    make_item()
    assert client.get('/books/1/price?currency=JPY',headers=viewer_headers).status_code == 422


def test_adapter(monkeypatch):
    monkeypatch.setenv('BOOK_RATES_URL','https://example.invalid/rates')
    response = Mock()
    monkeypatch.setattr('httpx.get', Mock(return_value=response))
    response.json.return_value = {'rate':.04}
    assert external_rate('EUR') == .04
    response.json.return_value = {'rate':0}
    with pytest.raises(RuntimeError):
        external_rate('EUR')

