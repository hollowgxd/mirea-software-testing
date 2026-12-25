"""Учебный пример из задания. Один и тот же тест для двух вариантов."""
from fastapi import FastAPI, HTTPException, Response
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field
import pytest, os
app = FastAPI()
ITEMS = {}


class ItemIn(BaseModel):
    name: str = Field(min_length=1)
    price: float = Field(gt=0)


@app.post('/items', status_code=201)
def create_item(item: ItemIn):
    key = len(ITEMS)+1 if os.getenv('BUG') else max(ITEMS, default=0)+1
    ITEMS[key] = item.model_dump()
    return {'id':key,**ITEMS[key]}


@app.delete('/items/{item_id}', status_code=204)
def delete_item(item_id:int):
    if item_id not in ITEMS:
        raise HTTPException(404)
    del ITEMS[item_id]
    return Response(status_code=204)


@pytest.fixture(autouse=True)
def reset():
    ITEMS.clear()
    yield
    ITEMS.clear()


def test_gap():
    with TestClient(app) as client:
        def make(n):
            return client.post('/items',json={'name':n,'price':1}).json()['id']
        a,b = make('A'),make('B')
        assert client.delete('/items/'+str(a)).status_code==204
        c = make('C')
        assert c != b
        assert ITEMS[b]['name']=='B'

