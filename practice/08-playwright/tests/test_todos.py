import re
import pytest
from playwright.sync_api import expect
from pages import Login, Todos


def test_login(page):
    Login(page).sign_in()
    expect(Todos(page).heading).to_be_visible()


@pytest.mark.parametrize('username,password', [
    ('user','wrong'),('unknown','user123'),('',''),('user','')
],ids=['password','login','empty','missing-password'])
def test_invalid_login(page,username,password):
    Login(page).sign_in(username,password)
    expect(page.get_by_role('alert')).to_have_text('Неверный логин или пароль')


def test_guest_redirect(page):
    page.goto('/')
    expect(page).to_have_url(re.compile('/login$'))


def test_logout(page):
    Login(page).sign_in()
    Todos(page).button("Выйти").click()
    expect(page.get_by_label("Логин",exact=True)).to_be_visible()
    page.goto("/")
    expect(page).to_have_url(re.compile('/login$'))


def test_empty(ui):
    expect(ui.empty).to_be_visible()
    expect(ui.rows).to_have_count(0)
    expect(ui.count(0)).to_be_visible()


def test_add(ui):
    ui.add("Книга")
    expect(ui.titles).to_have_text(["Книга"])
    expect(ui.field).to_have_value("")
    expect(ui.empty).to_be_hidden()


def test_order(ui):
    ui.add("Первая")
    expect(ui.rows).to_have_count(1)
    ui.add("Вторая")
    expect(ui.titles).to_have_text(["Первая","Вторая"])
    expect(ui.count(2)).to_be_visible()


def test_complete(ui):
    ui.seed("Кофе")
    ui.complete("Кофе")
    expect(ui.rows).to_have_class(re.compile(r"\bdone\b"))
    expect(ui.checkbox("Кофе")).to_be_checked()
    expect(ui.count(0)).to_be_visible()


def test_delete(ui):
    ui.seed("Кофе","Хлеб")
    ui.remove("Кофе")
    expect(ui.titles).to_have_text(["Хлеб"])
    expect(ui.count(1)).to_be_visible()


def test_reload(ui):
    ui.add("Сохранить")
    expect(ui.rows).to_have_count(1)
    ui.p.reload()
    expect(ui.titles).to_have_text(["Сохранить"])


def mixed(ui):
    ui.seed("Новая","Готовая")
    ui.complete("Готовая")
    expect(ui.count(1)).to_be_visible()
    expect(ui.rows.nth(1)).to_have_class(re.compile(r"\bdone\b"))


def test_active(ui):
    mixed(ui)
    ui.button("Активные").click()
    expect(ui.titles).to_have_text(["Новая"])
    expect(ui.button("Активные")).to_have_attribute("aria-pressed","true")
    expect(ui.button("Все")).to_have_attribute("aria-pressed","false")


def test_completed_filter(ui):
    mixed(ui)
    ui.button("Выполненные").click()
    expect(ui.titles).to_have_text(["Готовая"])
    expect(ui.button("Выполненные")).to_have_attribute("aria-pressed","true")


def test_all(ui):
    mixed(ui)
    ui.button("Активные").click()
    ui.button("Все").click()
    expect(ui.titles).to_have_text(["Новая","Готовая"])
    expect(ui.button("Все")).to_have_attribute("aria-pressed","true")


def test_counter_series(ui):
    mixed(ui)
    ui.remove("Новая")
    expect(ui.count(0)).to_be_visible()
    ui.checkbox("Готовая").uncheck()
    expect(ui.count(1)).to_be_visible()


@pytest.mark.parametrize("title",["","    "],ids=["empty","spaces"])
def test_empty_title(ui,title):
    ui.add(title)
    expect(ui.alert).to_have_text("Название не может быть пустым")
    expect(ui.rows).to_have_count(0)


@pytest.mark.parametrize("title,expected",[
    ("x"*100,"x"*100),("x"*101,None),("  Хлеб  ","Хлеб"),
    ("а"*101,None),("а","а"),("а"*100,"а"*100)
],ids=["limit","over","trim","variant-1","one","cyrillic-100"])
def test_boundaries(ui,title,expected):
    ui.add(title)
    if expected is None:
        expect(ui.alert).to_have_text("Название не длиннее 100 символов")
        expect(ui.rows).to_have_count(0)
    else:
        expect(ui.titles).to_have_text([expected])


def test_duplicate(ui):
    ui.seed("Купить хлеб")
    expect(ui.rows).to_have_count(1)
    ui.add("КУПИТЬ ХЛЕБ")
    expect(ui.alert).to_have_text("Такая задача уже есть")
    expect(ui.rows).to_have_count(1)


def test_load_503(new_page):
    p=new_page()
    p.route("**/api/todos",lambda r:r.fulfill(status=503,json={}))
    p.goto("/")
    expect(Todos(p).alert).to_have_text("Не удалось загрузить задачи. Попробуйте ещё раз.")


def test_failed_post(ui):
    ui.seed("Старая")
    expect(ui.rows).to_have_count(1)
    ui.p.route("**/api/todos",lambda r:r.fulfill(status=500,json={})
               if r.request.method=='POST' else r.continue_())
    ui.add("Важная")
    expect(ui.alert).to_have_text("Ошибка сервера. Попробуйте ещё раз.")
    expect(ui.field).to_have_value("Важная")
    expect(ui.titles).to_have_text(["Старая"])


def test_disconnected(ui):
    ui.p.route("**/api/todos",lambda r:r.abort())
    ui.add("Сеть")
    expect(ui.alert).to_have_text("Ошибка сети. Попробуйте ещё раз.")
    expect(ui.field).to_have_value("Сеть")
    expect(ui.rows).to_have_count(0)


def test_seeded_data(ui):
    ui.seed("API-1","API-2")
    expect(ui.titles).to_have_text(["API-1","API-2"])


def test_two_contexts(ui,new_page):
    other=Todos(new_page())
    other.p.goto("/")
    expect(other.empty).to_be_visible()
    ui.add("Синхронизация")
    expect(ui.titles).to_have_text(["Синхронизация"])
    other.p.reload()
    expect(other.titles).to_have_text(["Синхронизация"])


def test_last_removed(ui):
    ui.seed("Стереть")
    ui.remove("Стереть")
    expect(ui.empty).to_be_visible()
    expect(ui.rows).to_have_count(0)

