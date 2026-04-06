## Задача 5.3: Application — Account Use Cases (CRUD)

### Цель
Реализовать слой use cases для управления счетами, обеспечив полный CRUD через Unit of Work.

### Контекст
- Domain Layer готов: `Account` entity с методами `deposit`, `withdraw`, `update_name`, `activate`, `deactivate`
- Infrastructure готова: `SQLAccountRepository`, `AccountModel`, UoW уже содержит `account_repo`
- Доменные исключения: `AccountNotFoundError`, `InsufficientFundsError`
- Паттерн use case уже задан в `CreateUserUseCase` — принимает UoW, работает через `async with self.uow as uow`
- Директории `src/application/accounts/dto/` и `src/application/accounts/use_cases/` уже созданы (пустые `__init__.py`)

### Что нужно реализовать

**1. DTO** — `src/application/accounts/dto/account_dto.py`:
- `CreateAccountDTO` (Pydantic BaseModel) — поля: `name: str`, `account_type: AccountType`, `currency: Currency`, `balance: Decimal` (опционально, default=0). Валидация: `name` минимум 2 символа после strip, `balance` >= 0
- `UpdateAccountDTO` (Pydantic BaseModel) — поля: `name: str | None = None`, `is_active: bool | None = None`. Хотя бы одно поле должно быть заполнено (model_validator)
- `AccountDTO` (Pydantic BaseModel, выходной) — все поля Account entity: `id`, `user_id`, `name`, `account_type`, `currency`, `balance`, `is_active`, `created_at`, `updated_at`

**2. Исключения** — `src/application/accounts/exceptions.py`:
- `AccountAccessDeniedError` — попытка доступа к чужому счёту

**3. Use Cases** — `src/application/accounts/use_cases/account_use_cases.py`:

- **`CreateAccountUseCase`** — принимает `IUnitOfWork`. Метод `execute(user_id: UUID, dto: CreateAccountDTO) -> AccountDTO`. Создаёт `Account` entity, сохраняет через `uow.account_repo.create()`, коммитит, возвращает `AccountDTO`

- **`GetAccountUseCase`** — принимает `IUnitOfWork`. Метод `execute(user_id: UUID, account_id: UUID) -> AccountDTO`. Получает аккаунт, проверяет принадлежность пользователю (иначе `AccountAccessDeniedError`), проверяет существование (иначе `AccountNotFoundError`)

- **`GetUserAccountsUseCase`** — принимает `IUnitOfWork`. Метод `execute(user_id: UUID) -> list[AccountDTO]`. Возвращает все счета пользователя

- **`UpdateAccountUseCase`** — принимает `IUnitOfWork`. Метод `execute(user_id: UUID, account_id: UUID, dto: UpdateAccountDTO) -> AccountDTO`. Получает аккаунт, проверяет владельца, применяет изменения через доменные методы (`update_name`, `activate`/`deactivate`), сохраняет через `uow.account_repo.update()`, коммитит

- **`DeleteAccountUseCase`** — принимает `IUnitOfWork`. Метод `execute(user_id: UUID, account_id: UUID) -> None`. Проверяет существование и владельца, удаляет через `uow.account_repo.delete()`

**4. Unit тесты** — `tests/unit/application/test_account_use_cases.py`:
- Мокать `IUnitOfWork` (с мок-репозиторием внутри) через `AsyncMock` / `MagicMock`
- Тесты для каждого use case:
  - `CreateAccountUseCase`: успешное создание, проверка что `commit()` вызван
  - `GetAccountUseCase`: успех, `AccountNotFoundError` если не найден, `AccountAccessDeniedError` если чужой
  - `GetUserAccountsUseCase`: возвращает список, пустой список
  - `UpdateAccountUseCase`: обновление имени, обновление статуса, оба сразу, `AccountNotFoundError`, `AccountAccessDeniedError`
  - `DeleteAccountUseCase`: успех, `AccountNotFoundError`, `AccountAccessDeniedError`

### Требования к реализации
- Type hints на всех аргументах, возвращаемых значениях, полях классов
- Docstrings на публичных классах и методах (Google style)
- Каждый use case работает через `async with self.uow as uow:` — как в `CreateUserUseCase`
- `AccountDTO` — **выходной** иммутабельный объект, никогда не возвращай доменный `Account`
- Проверка владельца (`user_id`) обязательна в Get/Update/Delete — это авторизация на уровне данных
- `Decimal` для `balance` — без float

### Критерии приёмки
- [ ] `CreateAccountDTO`, `UpdateAccountDTO`, `AccountDTO` реализованы с валидацией
- [ ] `AccountAccessDeniedError` создан
- [ ] 5 use cases реализованы, каждый через UoW
- [ ] Проверка владельца в Get/Update/Delete
- [ ] Unit тесты покрывают все use cases (успех + ошибки) — минимум 12 тестов
- [ ] `uv run pytest tests/unit/application/test_account_use_cases.py` — все проходят
- [ ] `uv run ruff check src/application/accounts/` — без ошибок
- [ ] `uv run mypy src/application/accounts/` — без ошибок

### ⚠️ Типичные ошибки в этой задаче
1. **Забыть проверку владельца** — `account.user_id != user_id` должна быть в каждом Get/Update/Delete, иначе любой пользователь может читать/менять чужие счета
2. **Вернуть доменную модель вместо DTO** — use case должен возвращать `AccountDTO`, не `Account`
3. **Не вызвать `await uow.commit()`** — без коммита данные не сохранятся
4. **Мутировать entity напрямую вместо доменных методов** — используй `account.update_name()`, `account.activate()`, а не `account.name = ...`
5. **Обращаться к репозиторию вне контекстного менеджера UoW** — все операции только внутри `async with self.uow as uow:`
6. **Не проверить `AccountNotFoundError` перед проверкой владельца** — сначала проверь что аккаунт существует, потом — что он принадлежит пользователю
