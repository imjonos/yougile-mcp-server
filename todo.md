# TODO

## Sprint 1 — Read-only MVP

### 1. Инициализация проекта
- [x] Создать `pyproject.toml`
- [x] Подключить зависимости: `mcp`, `httpx`, `pydantic`, `pydantic-settings`
- [x] Подключить dev-зависимости: `pytest`, `respx`
- [x] Настроить `src`-layout
- [x] Создать базовую структуру каталогов:
  - [x] `src/yougile_mcp_server/`
  - [x] `src/yougile_mcp_server/clients/`
  - [x] `src/yougile_mcp_server/schemas/`
  - [x] `src/yougile_mcp_server/services/`
  - [x] `tests/`

### 2. Служебные файлы
- [x] Создать `.gitignore`
- [x] Добавить `.env` в `.gitignore`
- [x] Создать `.env.example`
- [x] Создать `README.md` с черновым описанием проекта

### 3. Конфигурация
- [x] Создать `src/yougile_mcp_server/config.py`
- [x] Описать `Settings` через `pydantic-settings`
- [x] Поддержать переменные:
  - [x] `YOUGILE_API_KEY`
  - [x] `YOUGILE_BASE_URL`
  - [x] `YOUGILE_TIMEOUT_SECONDS`
- [x] Добавить валидацию обязательного API-ключа
- [x] Подготовить понятную ошибку, если токен отсутствует

### 4. Базовые ошибки
- [x] Создать `src/yougile_mcp_server/errors.py`
- [x] Описать исключения:
  - [x] `ConfigurationError`
  - [x] `AuthenticationError`
  - [x] `NotFoundError`
  - [x] `ConflictError`
  - [x] `YouGileApiError`

### 5. Доменные схемы read-only
- [x] Создать `src/yougile_mcp_server/schemas/project.py`
- [x] Создать `src/yougile_mcp_server/schemas/board.py`
- [x] Создать `src/yougile_mcp_server/schemas/column.py`
- [x] Создать `src/yougile_mcp_server/schemas/task.py`
- [x] Описать нормализованные модели:
  - [x] `Project`
  - [x] `Board`
  - [x] `Column`
  - [x] `Task`
- [x] Создать модели аргументов для:
  - [x] `list_boards`
  - [x] `list_columns`
  - [x] `list_tasks`

### 6. HTTP-клиент YouGile
- [x] Создать `src/yougile_mcp_server/clients/yougile_client.py`
- [x] Настроить базовый `httpx`-клиент
- [x] Добавить base URL
- [x] Добавить заголовок авторизации
- [x] Добавить timeout
- [x] Реализовать общий request helper
- [x] Реализовать методы:
  - [x] `list_projects()`
  - [x] `list_boards(project_id)`
  - [x] `list_columns(board_id)`
  - [x] `list_tasks(board_id, column_id, limit=50)`

### 7. Сервисный слой read-only
- [x] Создать `src/yougile_mcp_server/services/projects.py`
- [x] Создать `src/yougile_mcp_server/services/boards.py`
- [x] Создать `src/yougile_mcp_server/services/columns.py`
- [x] Создать `src/yougile_mcp_server/services/tasks.py`
- [x] Реализовать сервисы:
  - [x] `list_projects`
  - [x] `list_boards`
  - [x] `list_columns`
  - [x] `list_tasks`
- [x] Нормализовать ответы в Pydantic-модели

### 8. MCP-сервер
- [x] Создать `src/yougile_mcp_server/server.py`
- [x] Поднять MCP server через Python SDK
- [x] Зарегистрировать tools:
  - [x] `list_projects`
  - [x] `list_boards`
  - [x] `list_columns`
  - [x] `list_tasks`
- [x] Добавить валидацию аргументов tools
- [x] Добавить единый формат успешного ответа
- [x] Добавить единый формат ошибок

### 9. Тесты Sprint 1
- [x] Создать `tests/test_config.py`
- [x] Создать `tests/test_schemas.py`
- [x] Создать `tests/test_yougile_client.py`
- [x] Создать `tests/test_tools.py`
- [x] Проверить:
  - [x] чтение `.env`
  - [x] ошибку при отсутствии токена
  - [x] успешное получение проектов
  - [x] успешное получение досок
  - [x] успешное получение колонок
  - [x] успешное получение задач
  - [x] обработку 401/404 ошибок API

### 10. Документация Sprint 1
- [x] Описать в `README.md`, как установить зависимости
- [x] Описать, как заполнить `.env`
- [x] Описать, как запустить сервер
- [x] Описать read-only tools и их аргументы
- [x] Добавить пример сценария:
  - [x] получить проекты
  - [x] выбрать проект
  - [x] получить доски
  - [x] получить колонки
  - [x] получить задачи нужной колонки

### Definition of Done — Sprint 1
- [x] Сервер стартует локально
- [x] Токен читается из `.env`
- [x] Агент может получить список проектов
- [x] Агент может получить список досок проекта
- [x] Агент может получить список колонок доски
- [x] Агент может получить список задач конкретной колонки
- [x] Основные тесты проходят

## Sprint 2 — Final MVP

### 11. Доменные схемы write-операций
- [x] Создать `src/yougile_mcp_server/schemas/comment.py`
- [x] Создать `src/yougile_mcp_server/schemas/timer.py`
- [x] Дополнить `schemas/task.py`, если нужны поля после create/move
- [x] Описать модели:
  - [x] `Comment`
  - [x] `TimerState`
- [x] Создать модели аргументов для:
  - [x] `create_task`
  - [x] `move_task`
  - [x] `start_task_timer`
  - [x] `stop_task_timer`
  - [x] `add_task_comment`

### 12. Реализация write-методов клиента
- [x] Добавить в `yougile_client.py` метод `create_task(...)`
- [x] Добавить метод `move_task(task_id, column_id)`
- [x] Добавить метод `start_task_timer(task_id)`
- [x] Добавить метод `stop_task_timer(task_id)`
- [x] Добавить метод `add_task_comment(task_id, text)`
- [x] Нормализовать обработку ошибок для write-операций

### 13. Реализация сервисов write-операций
- [x] Дополнить `services/tasks.py` методом `create_task`
- [x] Дополнить `services/tasks.py` методом `move_task`
- [x] Создать `src/yougile_mcp_server/services/timers.py`
- [x] Создать `src/yougile_mcp_server/services/comments.py`
- [x] Реализовать сервисы:
  - [x] `create_task`
  - [x] `move_task`
  - [x] `start_task_timer`
  - [x] `stop_task_timer`
  - [x] `add_task_comment`

### 14. MCP tools для write-операций
- [x] Зарегистрировать tool `create_task`
- [x] Зарегистрировать tool `move_task`
- [x] Зарегистрировать tool `start_task_timer`
- [x] Зарегистрировать tool `stop_task_timer`
- [x] Зарегистрировать tool `add_task_comment`
- [x] Проверить единообразие формата ответов для всех tools
- [x] Проверить единообразие ошибок для всех tools

### 15. Негативные сценарии и устойчивость
- [x] Обработать кейс: задача не найдена
- [x] Обработать кейс: колонка не найдена
- [x] Обработать кейс: таймер уже запущен
- [x] Обработать кейс: таймер не запущен
- [x] Обработать кейс: пустой комментарий
- [x] Обработать кейс: пустой title при создании задачи
- [x] Проверить, что секреты не логируются

### 16. Тесты Sprint 2
- [x] Дополнить `tests/test_yougile_client.py`
- [x] Дополнить `tests/test_tools.py`
- [x] Добавить тесты на:
  - [x] создание задачи
  - [x] перемещение задачи
  - [x] запуск таймера
  - [x] остановку таймера
  - [x] добавление комментария
  - [x] ошибки write-операций
- [x] Проверить, что read-only сценарии не сломались

### 17. Финальная документация
- [x] Обновить `README.md`
- [x] Описать все tools и их аргументы
- [x] Добавить примеры write-сценариев
- [x] Добавить пример полного рабочего сценария:
  - [x] получить проекты
  - [x] выбрать проект
  - [x] получить доски
  - [x] выбрать доску
  - [x] получить колонки
  - [x] получить задачи колонки
  - [x] создать задачу
  - [x] переместить задачу
  - [x] запустить таймер
  - [x] остановить таймер
  - [x] добавить комментарий

### 18. Smoke test финального MVP
- [x] Запустить MCP-сервер локально
- [x] Проверить регистрацию всех tools
- [x] Вручную прогнать read-only flow
- [x] Вручную прогнать write flow
- [x] Проверить, что ответы удобны для LLM
- [x] Зафиксировать оставшиеся ограничения в README

### Definition of Done — Sprint 2
- [x] Реализованы все 9 tools
- [x] Сервер работает через `.env`
- [x] Read-only и write сценарии проходят
- [x] Ошибки API отображаются предсказуемо
- [x] README описывает установку, запуск и использование
- [x] MVP готов к подключению в агент
