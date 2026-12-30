# Лабораторна робота №12
Операції CRUD та пошук даних з використанням агрегацій в MongoDB

## Мета роботи
Навчитися підключати MongoDB до Express, описувати дані схемою Mongoose, виконувати CRUD, фільтрувати, сортувати та розбивати результати на сторінки, будувати aggregation pipelines, перевіряти API і розгортати сервер на Render.

## Що було реалізовано
- підключення до MongoDB через Mongoose (`src/config/database.js`), URI зберігається у змінній середовища;
- модель `Sensor` з перевірками `required`, `enum`, `min`/`max` та індексами `location`, `status`, `batteryLevel`;
- CRUD: `GET`, `POST`, `PUT`/`PATCH`, `DELETE` для `/api/sensors`;
- фільтри, пошук за назвою і містом, сортування та пагінація;
- статистика: `summary`, `by-location`, `by-status`, `low-battery`, `top-noise`;
- розширений пошук `/api/sensors/search` через `$facet`;
- наповнення 30 вигаданими датчиками (лише якщо колекція порожня), маршрут `/health`.

## Aggregation pipeline
Кожен етап отримує результат попереднього: `$match` відбирає документи, `$group` обчислює показники, `$project` формує поля відповіді, `$sort` задає порядок. У `/search` етап `$facet` одночасно повертає сторінку даних і загальну кількість. `$match` стоїть перед `$facet`, щоб фільтрація могла використати індекс.

## Перевірка API
Локальна перевірка: Node.js 22, MongoDB 8.0.40, чиста колекція з 30 датчиків.

| Запит після `/api/sensors` | Результат |
| --- | --- |
| `?status=active` | 15 записів |
| `?location=Львів` | 6 записів |
| `?minBattery=20&maxBattery=80` | 15 записів |
| `?search=Sensor` | 30 записів |
| `?isOnline=true` | 15 записів |
| `?status=active&location=Львів` | 3 записи |
| `?page=2&limit=10` | 10 записів, total=30, totalPages=3 |
| `/statistics/summary` | total=30, active=15, inactive=10, lowBattery=5, avgBattery=56.5, avgNoise=62, maxNoise=94 |
| `/statistics/by-location` | 5 міст |
| `/statistics/by-status` | active=15, inactive=10, maintenance=5 |
| `/statistics/low-battery` | 5 датчиків |
| `/statistics/top-noise?limit=5` | 94, 93, 92, 91, 90 дБ |
| `/search?location=Львів&minNoise=40&page=1&limit=5` | 5 записів, total=5, totalPages=1 |

CRUD: створення повернуло новий `_id`; після перезапуску сервера запис зберігся (200); оновлення заряду до 75 - 200; видалення - 204, повторне - 404. Помилки: некоректний id, `page=0`, значення поза діапазоном і зламаний JSON - 400; відсутній документ - 404.

## Індекси
`getIndexes()` показав `_id_`, `location_1`, `status_1`, `batteryLevel_1`. Запит за `location: "Львів"` виконано через `IXSCAN`: `nReturned = 6`, `totalDocsExamined = 6`.

## Результат роботи
Репозиторій: [вставити посилання на lab_12 у GitHub]

Сервер на Render: [вставити посилання]

![MongoDB Atlas, колекція sensors](./screenshots/atlas.png)

![Відповідь /health на Render](./screenshots/health.png)

![CRUD-запити](./screenshots/crud.png)

![Статистика](./screenshots/statistics.png)

## Висновок
Масив у пам’яті замінено базою MongoDB, тому дані зберігаються після перезапуску сервера. Закріплено роботу зі схемою Mongoose, CRUD, фільтрами, пагінацією, агрегаціями та індексами.

## Контрольні питання

**1. Чим Schema відрізняється від Model?**  
Schema описує поля та правила, Model виконує запити до колекції.

**2. Чим find() відрізняється від aggregate()?**  
find() повертає документи за фільтром, aggregate() також групує та обчислює нові результати.

**3. Для чого потрібна пагінація?**  
Щоб повертати дані частинами і зменшити обсяг відповіді.

**4. Для чого потрібен індекс?**  
Прискорює пошук, але займає місце та оновлюється під час запису.

**5. Чому URI бази не зберігають у коді?**  
Він містить пароль і не повинен потрапити в Git.

**6. Що робить runValidators?**  
Вмикає перевірки схеми під час оновлення.
