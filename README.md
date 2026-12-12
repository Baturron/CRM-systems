# CRM-система

Веб-приложение на Django для управления услугами, рекламными кампаниями,
потенциальными и активными клиентами, контрактами и статистикой кампаний.

## Установка и запуск

Требуется Python 3.10+ и PostgreSQL. Установите зависимости и задайте параметры
подключения через переменные окружения `POSTGRES_DB`, `POSTGRES_USER`,
`POSTGRES_PASSWORD`, `POSTGRES_HOST` и `POSTGRES_PORT`:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DJANGO_SECRET_KEY='ваш-случайный-секрет'
export POSTGRES_DB=crm
export POSTGRES_USER=postgres
export POSTGRES_PASSWORD='пароль-пользователя-БД'
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

`DJANGO_SECRET_KEY` обязателен при выключенном `DJANGO_DEBUG` (по умолчанию).
Для production за HTTPS задайте `DJANGO_SECURE_SSL_REDIRECT=true`,
`DJANGO_SECURE_COOKIES=true` и `DJANGO_SECURE_HSTS_SECONDS` после настройки
TLS и reverse proxy.

Создайте пользователей и назначьте группы «Оператор», «Маркетолог» или
«Менеджер» через `/admin/`. Django создаёт эти группы и назначает им разрешения
при миграции. Суперпользователи имеют полный доступ. Загруженные документы
контрактов сохраняются в `media/contracts/`.

Оператор создаёт потенциальных клиентов; менеджер просматривает и редактирует
их, создаёт контракты и переводит клиентов в активные. Маркетолог ведёт услуги
и рекламные кампании. Новая кампания создаётся как черновик и проходит этапы
«Черновик → Активна → Завершена»; запуск и завершение доступны маркетологу.
Статистика показывает число потенциальных и активных клиентов, продажи по
контрактам и отношение выручки к бюджету.

Для разработки без PostgreSQL можно явно включить SQLite:
`DJANGO_DB_ENGINE=sqlite python manage.py test`.

## Проверки

```bash
DJANGO_SECRET_KEY='local-test-secret' DJANGO_DB_ENGINE=sqlite python manage.py test
DJANGO_SECRET_KEY='local-test-secret' DJANGO_DB_ENGINE=sqlite python manage.py check
DJANGO_SECRET_KEY='local-test-secret' pylint config crm
```
