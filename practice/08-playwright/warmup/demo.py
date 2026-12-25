from playwright.sync_api import expect
from pages import Todos


def test_flaky(authed_page):
    # Намеренно ненадёжная конструкция из разминки; не используется в основных тестах.
    Todos(authed_page).add("Купить молоко")
    authed_page.wait_for_timeout(300)
    assert authed_page.get_by_test_id("todo-item").count() == 1


def test_fixed(authed_page):
    ui=Todos(authed_page)
    ui.add("Купить молоко")
    expect(ui.rows).to_have_count(1)
    expect(ui.titles).to_have_text(["Купить молоко"])

