# Psywealth Lusher MCP — 0.4.0

Автономный MCP-сервер для **двух полных ранжирований восьми цветов**. Инструменты `luscher_instructions` и `luscher_result` работают без БД: пользовательский MCP-клиент показывает HEX-карточки, собирает два порядка и получает JSON-отчёт. Инструмент `luscher_start` открывает интерактивный MCP Apps HTML-ресурс в совместимом клиенте. Учётные записи, история и клиническая интерпретация не предусмотрены.

**Научная оговорка:** тест Люшера не должен использоваться для диагнозов, оценки пригодности или профессиональных решений. Продукт выводит лишь предпочтения и согласованность двух ранжирований. Оригинальные защищённые таблицы интерпретаций не включены, права на их распространение не заявлены.

## Локальный запуск (Python 3.10+)

```bash
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/python -m unittest discover -s tests -v
# Стандартный режим MCP для локальных клиентов:
.venv/bin/psywealth-luscher-mcp
```

В конфигурации локального MCP-клиента укажите `command` = абсолютный путь к `.venv/bin/psywealth-luscher-mcp` и `args` = `[]`.

## Удалённое развёртывание (отдельный продукт, не затрагивая WQT)

1. Клонировать https://github.com/simpleinventions/psywealth-luscher-mcp.git .
2. На Ubuntu 22.04+ с Python 3.10+ создать отдельного системного пользователя `si-mcp-psy`, каталоги `/srv/si/mcp/psywealth-luscher-mcp/repository`, `/srv/si/mcp/psywealth-luscher-mcp/venv` и конфигурацию `/etc/si/psywealth-luscher-mcp/`.
3. Клонировать исходники в `repository`, создать venv, выполнить `venv/bin/python -m pip install repository/` и `venv/bin/python -m unittest discover -s repository/tests -v`.
4. Установить systemd unit из `deploy/si-psywealth-luscher-mcp.service`; отредактировать пути при необходимости. Проверить `systemctl status si-psywealth-luscher-mcp` и `journalctl -u si-psywealth-luscher-mcp`.
5. В Nginx настроить **новый отдельный location** `/psy/luscher/mcp` с `proxy_pass http://127.0.0.1:18102/mcp` и заголовками `Host`, `X-Forwarded-Proto`, без отключения TLS. Для простого проксирования учитывать поведение MCP Streamable HTTP (включая заголовки `Accept` и методы); выполнить реальный `tools/list` и вызов инструмента, не ограничиваясь HTTP 200.
6. **Обязательно** до публикации удалённой точки добавить проверенную авторизацию MCP (OAuth или внешний gateway), ограничение запросов, лимиты тела и логирование без ответов. Только после этого открывать маршрут извне. Не считать примерный unit готовым production security profile.

Статус: код 0.4.0 требует прохождения интеграционных тестов и проверки UI в совместимом host перед обновлением production.

## Пример вызова логики

```python
from psywealth_luscher.scoring import score
order = ["gray", "blue", "green", "red", "yellow", "violet", "brown", "black"]
print(score(order, list(reversed(order))))
```

## Интеграция со scoring engine

В текущем инженерном реестре реальный интерфейс существующего scoring engine не указан. `score(first, second)` — сменяемая точка интеграции. Не подключать внешние схемы оценивания, не проверив контракт и лицензирование.

## MCP Apps UI

- `luscher_start` → `ui://widget/luscher-v040.html` (`text/html;profile=mcp-app`).
- HTML включён в Python-пакет, без CDN и сторонних сетевых запросов.
- Виджет использует JSON-RPC MCP Apps bridge, получает палитру через luscher_instructions и вызывает luscher_result после двух проходов. Без совместимого host HTML не проводит вычисления.
- Интеграционный тест: `python -m unittest discover -s tests -v`. Он проверяет MCP stdio, метаданные, чтение ресурса и результат. Визуальный тест host выполняется отдельно.

## Internationalization / extended reports

English is the default. All three tools accept `locale` (en, es, ru; regional tags normalized, unknown languages fall back to en). The widget supports language switching without clearing selections. `luscher_result` accepts optional `checkin` with integer mood, energy, stress and comfort values 0–10; omitted fields stay unanswered. Reports describe observed preferences and cultural associations, not inferred psychological conditions. Self-reported values are not a validated scale. Existing Russian compatibility fields and numeric scoring are retained.

## UI polish v0.4.0

Responsive light/dark styling, a choice between color-only report and optional emotional check-in, accessible 0–10 sliders with explicit unanswered state, clear/skip controls, ranked color tiles, round-by-round comparison and self-report bars. Both skip routes send no ratings. No change to scoring or MCP tool signatures. Browser/host acceptance testing is required separately from stdio tests.

## PSY-016: Reflection engine

The additive `reflection_report` field separates symbolic prompts from observed rankings and optional direct self-report. No psychological state is inferred from colors. Sources and limitations are included in each report. The descriptive bands are not validated clinical thresholds. See `docs/methodology.md`.
