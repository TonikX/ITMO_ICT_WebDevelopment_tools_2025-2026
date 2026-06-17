# API

## Основные эндпоинты

### Category

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/categories` | список категорий |
| GET | `/categories/{id}` | категория со списком её операций (one-to-many) |
| POST | `/categories` | создать категорию |
| PUT | `/categories/{id}` | обновить категорию |
| DELETE | `/categories/{id}` | удалить категорию |

### Tag

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/tags` · `/tags/{id}` | список / по id |
| POST · PUT · DELETE | `/tags` · `/tags/{id}` | CRUD тегов |

### Transaction

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/transactions` | список операций |
| GET | `/transactions/{id}` | операция с вложенными `category` и `tags` |
| POST | `/transactions` | создать операцию |
| PUT | `/transactions/{id}` | обновить операцию |
| DELETE | `/transactions/{id}` | удалить операцию |
| POST | `/transactions/{id}/tags` | привязать тег с `importance_level` |
| GET | `/transactions/{id}/tags` | теги операции с `importance_level` |
| DELETE | `/transactions/{id}/tags/{tag_id}` | отвязать тег |

CRUD реализован через `select`, `session.get`, `session.add`, `session.commit`,
`session.refresh` и `model_validate`. Для вывода используются `response_model`
(в т.ч. вложенные схемы `TransactionReadDetailed`, `CategoryReadDetailed`).

## Примеры запросов и ответов

### Создание категории

```http
POST /categories
{ "title": "Еда" }
```
```json
{ "id": 1, "title": "Еда", "user_id": null }
```

### Создание операции

```http
POST /transactions
{ "title": "Продукты", "amount": 3500, "transaction_type": "expense", "category_id": 1 }
```
```json
{ "id": 1, "title": "Продукты", "amount": 3500.0,
  "transaction_type": "expense", "category_id": 1, "user_id": null }
```

### Детальная операция (вложенные объекты)

```http
GET /transactions/1
```
```json
{
  "id": 1, "title": "Продукты", "amount": 3500.0,
  "transaction_type": "expense", "category_id": 1,
  "category": { "id": 1, "title": "Еда", "user_id": null },
  "tags": [ { "id": 1, "name": "супермаркет" } ]
}
```
