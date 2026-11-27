import asyncio
import json

import allure
import pytest
import pytest_asyncio
from aiohttp import web

from app import get_json


@pytest_asyncio.fixture
async def event_loop(): # возвращает полный цикл событий
    return asyncio.get_running_loop()


@pytest_asyncio.fixture
async def client(aiohttp_client): # фикстура client, запускаем локальный http сервер
    async def user(request):
        return web.json_response({"id": 1, "name": "Анна"})

    async def items(request):
        return web.json_response([{"id": 2}, {"id": 3}])

    server = web.Application()
    server.router.add_get("/user", user)   # создаем маршруты
    server.router.add_get("/items", items)
    return await aiohttp_client(server)


@allure.title("Получение JSON по адресу {path}") #
@allure.description("Ответ HTTP 200 преобразуется в объект Python.")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("aiohttp", "json")
@pytest.mark.asyncio # декоратор позволяет запускать тесты с async и await
@pytest.mark.parametrize(      #  в данном случае запускаем один тест дважды
    ("path", "expected"),
    [
        ("/user", {"id": 1, "name": "Анна"}), # для /user сравниваем объект с полями
        ("/items", [{"id": 2}, {"id": 3}]), # для /items сраванием список, ьассив с объектами айдишниками
    ],
    ids=["user", "items"],
)
async def test_get_json_success(client, event_loop, path, expected):
    assert asyncio.get_running_loop() is event_loop
    result = await get_json(str(client.make_url(path))) #превращаются в полноценные маршруты с помощью client.make_url
    allure.attach(  # прикрепляет json ответов, чтобы их можно было открыть в карточке теста
        json.dumps(result, ensure_ascii=False, indent=2),
        name="Тело ответа",
        attachment_type=allure.attachment_type.JSON,
    )
    assert result == expected


@allure.title("Обработка ответа HTTP 404")
@allure.description("Для отсутствующего маршрута get_json возвращает None.")
@allure.severity(allure.severity_level.NORMAL)
@allure.tag("aiohttp", "http-404")
@pytest.mark.asyncio
async def test_get_json_not_found(client):
    assert await get_json(str(client.make_url("/missing"))) is None # этот тест запрашивает /missing получает 404
                                                                    #и проверяет что функция вернула none