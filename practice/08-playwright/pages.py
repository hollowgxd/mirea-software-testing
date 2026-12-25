class Login:
    def __init__(self,page):
        self.p=page

    def sign_in(self,username="user",password="user123"):
        self.p.goto("/login")
        self.p.get_by_label("Логин",exact=True).fill(username)
        self.p.get_by_label("Пароль",exact=True).fill(password)
        self.p.get_by_role("button",name="Войти",exact=True).click()


class Todos:
    def __init__(self,page):
        self.p=page
        self.heading=page.get_by_role("heading",name="Список задач",exact=True)
        self.field=page.get_by_placeholder("Что нужно сделать?")
        self.rows=page.get_by_test_id("todo-item")
        self.titles=page.get_by_test_id("todo-title")
        self.empty=page.get_by_text("Задач пока нет",exact=True)
        self.alert=page.get_by_role("alert")

    def button(self,name):
        return self.p.get_by_role("button",name=name,exact=True)

    def add(self,title):
        self.field.fill(title)
        self.button("Добавить").click()

    def checkbox(self,title):
        return self.p.get_by_role("checkbox",name="Выполнено: "+title,exact=True)

    def complete(self,title):
        self.checkbox(title).check()

    def remove(self,title):
        self.button("Удалить: "+title).click()

    def count(self,n):
        return self.p.get_by_text(f"Осталось: {n}",exact=True)

    def seed(self,*titles):
        for name in titles:
            response=self.p.request.post("/api/todos",data={"title":name})
            if response.status!=201:
                raise RuntimeError(f"Ошибка подготовки: {response.status}")
        self.p.reload()

