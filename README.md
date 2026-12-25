# Технологии тестирования программных продуктов

В отчётах собраны тест-планы, сценарии и результаты проверок. Если программа не запускалась, в таблицах указан план или ожидаемый результат, а не отметка о прохождении.

## Практические работы

| Работа | Отчёт | Код и материалы |
| --- | --- | --- |
| ПР 1.0 | [Проверка основных функций книжного магазина](practice/01-0-smoke/REPORT.md) | — |
| ПР 1.1 | [Документация для классификатора треугольников](practice/01-1-learnqa/REPORT.md) | [`cases.md`](practice/01-1-learnqa/cases.md) |
| ПР 2 | [План тестирования книжного магазина](practice/02-test-plan/REPORT.md) | — |
| ПР 3 | [Три примера ошибок при работе с корзиной](practice/03-bug-reports/REPORT.md) | [`stand.html`](practice/03-bug-reports/stand.html) |
| ПР 4 | [Модульные тесты калькулятора](practice/04-calculator/REPORT.md) | [`test_calculator.py`](practice/04-calculator/test_calculator.py) |
| ПР 5 | [Проверка сервиса заказов с подменой хранилища](practice/05-order-service/REPORT.md) | [`test_order_service.py`](practice/05-order-service/test_order_service.py) |
| ПР 6 | [Обработка показаний датчика температуры](practice/06-temperature/REPORT.md) | [`test_temperature_sensor.py`](practice/06-temperature/test_temperature_sensor.py) |
| ПР 7 | [Автоматизация проверок API библиотеки](practice/07-api/REPORT.md) | [`test_books.py`](practice/07-api/tests/test_books.py) |
| ПР 8 | [Проверки интерфейса в Playwright](practice/08-playwright/REPORT.md) | [`test_todos.py`](practice/08-playwright/tests/test_todos.py) |

В ПР 3 ошибки воспроизводятся на отдельной странице, а не на сайте магазина. В ПР 7 и 8 ошибочные версии создаются во временных папках. В `results` для них сохранены отдельные протоколы.

## Лабораторные работы

| Работа | Отчёт | Код и материалы |
| --- | --- | --- |
| ЛР 1 | [Тестовые сценарии для классификатора треугольников](labs/01-learnqa/REPORT.md) | — |
| ЛР 2 | [План тестирования графического редактора Photoshop](labs/02-photoshop/REPORT.md) | — |
| ЛР 3 | [Сценарии проверки двух калькуляторов](labs/03-calculators/REPORT.md) | [`cases.md`](labs/03-calculators/cases.md) |

## Qt Test

| Работа | Отчёт | Код и материалы |
| --- | --- | --- |
| Qt 4 | [Арифметика и граничные значения в Qt Test](qt/04-calculator/REPORT.md) | [`testcalculator.cpp`](qt/04-calculator/testcalculator.cpp) |
| Qt 5 | [Тестирование OrderService с помощью Qt Test](qt/05-orders/REPORT.md) | [`testorderservice.cpp`](qt/05-orders/testorderservice.cpp) |

## Повторный запуск

Команды выполняются из папки выбранной работы. Для Python использовалась версия 3.12. Зависимости устанавливаются в отдельное окружение командой `python -m pip install -r requirements.txt`.

- ПР 4–6: `python -m pytest -v`. Команды измерения покрытия приведены в отчётах.
- ПР 7: `python experiment.py`.
- ПР 8: `python -m playwright install chromium`, затем `python experiment.py`. Если Chrome уже установлен, вместо загрузки браузера можно задать его путь в переменной `BROWSER_PATH`.
- Qt 4 и 5: нужен Qt 6 с модулем Test, qmake и компилятор C++17.

```bash
mkdir build && cd build
qmake6 ../tests.pro && make -j2
./run_tests -txt
```
