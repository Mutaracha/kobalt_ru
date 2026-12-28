# Архив прогонов **beta 12** (kobalt_ru)

**Версия: beta 12** (серия патчей `010`→`070`, upstream
`288a2bdb7bb4019a6ee005e9c461b4933c4aa8cc`, профиль
[`platforms/beta12`](../../../../platforms/beta12)). Сюда перенесены device-дампы
beta12-сборок с верхнего уровня `external/reports/` — байты не менялись
(`git mv`, история файлов сохранена).

Правило отбора: папка принадлежит beta 12, если её сборка названа в отчётах
`doc/reports/beta12-*.md`. Материалы beta 11 и старше остаются в
`external/reports/archive/` (общий архив) и на верхнем уровне
`external/reports/` — см. [`../../README.md`](../../../README.md).

Ссылки в документах обновлены на этот каталог: `external/reports/<сборка>/` →
`external/reports/archive/beta12/<сборка>/`.

## Что здесь

| Папка | Размер | Файлов | Разбор / приёмка |
|---|---|---|---|
| `09c1fd8` | 2,0 МБ | 1 | `beta12-hybrid-estimate-after-rotation`, `beta12-log-rotation-in-place-device` |
| `0f4e7cf` | 300 КБ | 1 | `beta12-search-count-lost` |
| `15b2861` | 328 КБ | 1 | `beta12-log-open-big-book`, `beta12-series-audit` |
| `15e1ccf` | 2,0 МБ | 2 | `beta12-comics-d12-gate`, `beta12-hybrid-device-checklist` |
| `22e866e` | 20 МБ | 4 | `beta12-ru-strings-audit` |
| `29a3422` | 960 КБ | 4 | `beta12-device-test-plan` |
| `2e33438e` | 4,7 МБ | 6 | `beta12-run-2e33438e-verdict`, `beta12-open-work` |
| `3027d8f` | 3,9 МБ | 9 | `beta12-comics-d12-gate`, `beta12-ru-strings-audit` |
| `381332a` | 208 КБ | 1 | `beta12-comics-rotation-freeze` |
| `558df4dc` | 4,8 МБ | 8 | `beta12-device-check-558df4dc` |
| `601f5386` | 5,1 МБ | 11 | `beta12-device-check-601f5386`, `beta12-open-work` |
| `6394cba` | 72 КБ | 1 | `beta12-run-6394cba2-opening` |
| `67e20b0` | 4,2 МБ | 7 | `beta12-device-check-59e55cfc`, `beta12-open-work` |
| `6a6c9ef` | 1,4 МБ | 1 | `beta12-device-check-rotation-slice` |
| `6c1488a` | 844 КБ | 1 | `beta12-log-rotation-landscape` |
| `6e242c9` | 240 КБ | 3 | `beta12-fb2-comics-roadmap` |
| `71516ea` | 36 КБ | 1 | `beta12-fork-verification` |
| `88825b6` | 5,3 МБ | 4 | `beta12-model-estimate-check`, `beta12-open-work` |
| `903c221` | 552 КБ | 2 | `beta12-device-test-plan` |
| `99cd5e8` | 544 КБ | 1 | `beta12-comics-phase2-measurements` |
| `a38e365e` | 3,4 МБ | 4 | `beta12-log-open-big-book`, `beta12-series-audit` |
| `a3b6bf2` | 900 КБ | 4 | `beta12-hybrid-device-checklist` |
| `a5f125bc` | 4,8 МБ | 8 | [разбор прогона](../../../../doc/reports/beta12-run-a5f125bc.md) |
| `a689e1e` | 216 КБ | 2 | `beta12-hybrid-estimate-after-rotation` |
| `ab9b783c` | 828 КБ | 4 | `beta12-hybrid-device-checklist` |
| `acd40ccf` | 3,8 МБ | 4 | [разбор прогона](../../../../doc/reports/beta12-run-acd40ccf.md) |
| `acf4753` | 740 КБ | 1 | `beta12-comics-rotation-freeze` |
| `b253a96` (b253a965) | 5,7 МБ | 9 | `beta12-device-check-b253a965` |
| `c980659c` | 13 МБ | 8 | `beta12-device-check-c980659c`, `beta12-open-work` |
| **`cf93698d`** | 4,2 МБ | 5 | **[разбор жалобы: назад → примечания, 0 %](../../../../doc/reports/beta12-run-cf93698d.md)** |
| `d41ccff` | 1,2 МБ | 2 | `beta12-comics-rotation-freeze` |
| `dcd8d083` | 3,0 МБ | 4 | `beta12-log-rotation-landscape` |
| `e06005d` | 1,2 МБ | 2 | `beta12-device-check-rotation-in-place` |
| `f3136f9` | 288 КБ | 1 | `beta12-log-open-big-book`, `beta12-series-audit` |
| `f751c24` | 188 КБ | 1 | `beta12-search-count-lost` |
| `search-run` | 3,5 МБ | 4 | `beta12-log-search-run`, `beta12-hybrid-device-checklist` |

Пути разборов — `doc/reports/<имя>.md`; папки дампов внутри — как их отдавало
устройство (`diagnostics.zip` / `dump.zip` + скриншоты).

## Самый свежий прогон beta 12

`cf93698d` (патч 070 **v13**): жалоба «переход с середины книги перебрасывает в
примечание, там появилось 0 %». Причина и исправление — в разборе
[`beta12-run-cf93698d.md`](../../../../doc/reports/beta12-run-cf93698d.md);
исправление в патче 070 **v14** (`2dfd5711`), оно на устройстве **не проверено** —
см. [`beta12-device-check-2dfd5711.md`](../../../../doc/reports/beta12-device-check-2dfd5711.md).

Дампы устройства **не являются** частью CI-входа: сборка кандидата их не читает,
они нужны только для разбора.
