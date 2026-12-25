"""Только локальный стенд; каждое испытание получает свой контекст."""
import os
from threading import Thread
from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright,expect
from pages import Todos

os.environ["TODO_TEST_MODE"] = "1"
from app import server


@pytest.fixture(scope="session")
def base_url():
    httpd=server.ThreadingHTTPServer(("127.0.0.1",0),server.Handler)
    thread=Thread(target=httpd.serve_forever,daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{httpd.server_port}"
    finally:
        httpd.shutdown()
        thread.join()
        httpd.server_close()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as pw:
        app=pw.chromium.launch(headless=True,executable_path=os.getenv("BROWSER_PATH") or None)
        yield app
        app.close()


@pytest.fixture(scope="session")
def saved_state(browser,base_url):
    ctx=browser.new_context(base_url=base_url)
    try:
        r=ctx.request.post("/api/login",data={"username":"user","password":"user123"})
        assert r.status==200
        return ctx.storage_state()
    finally:
        ctx.close()


@pytest.fixture(autouse=True)
def reset(browser,base_url):
    ctx=browser.new_context(base_url=base_url)
    try:
        assert ctx.request.post("/api/test/reset",data={}).status==204
    finally:
        ctx.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item,call):
    outcome=yield
    setattr(item,"rep_"+call.when,outcome.get_result())


@pytest.fixture
def new_page(browser,base_url,saved_state,request):
    contexts=[]
    def create(authorized=True):
        ctx=browser.new_context(base_url=base_url,storage_state=saved_state if authorized else None,
                                viewport={"width":1100,"height":740})
        contexts.append(ctx)
        if os.getenv("CAPTURE_TRACE"):
            ctx.tracing.start(screenshots=True,snapshots=True,sources=True)
        return ctx.new_page()
    yield create
    for i,ctx in enumerate(contexts):
        if os.getenv("CAPTURE_TRACE"):
            if getattr(getattr(request.node,'rep_call',None),'failed',False):
                ctx.tracing.stop(path=f"trace_{request.node.originalname}_{i}.zip")
            else:
                ctx.tracing.stop()
        ctx.close()


@pytest.fixture
def page(new_page):
    return new_page(False)


@pytest.fixture
def authed_page(new_page):
    p=new_page()
    p.goto("/")
    expect(Todos(p).empty).to_be_visible()
    return p


@pytest.fixture
def ui(authed_page):
    return Todos(authed_page)

