# Замеры открытия книг — карта диагностик в `external/reports`

Назначение: единый справочник по логам, которые используем для **сравнения
времени открытия** трёх классов книг — EPUB, большой FB2 и обычный FB2.
Каждая строка ниже — заливка пользователя в `external/reports/<хеш>/`
(хеш = коммит/метка сборки), внутри `diagnostics/events.jsonl` (+ `state.json`
с последней открытой книгой). Разбор логов — в
[item3-debug-notes.md](item3-debug-notes.md) (раунды указаны в скобках),
свод текущих чисел — в [плане, п.9](../../FB2_FORK_PLAN.md).

Метрика: `open-start → open-end` в одной сессии. Cold и hot различать всегда
(`document_cache_hit` / `model_cache_hit`, `fingerprint reused`); hot-числа
без cold — не сравнивать.

## EPUB — `Comics/Sin City vol 5.kepub.epub` (124 стр.)

| Диагностика | Замеры | Разбор |
|---|---|---|
| `external/reports/archive/beta12/29a3422/diagnosticsB3.zip` (прогон B1–B4, `973b5f0`) | open **1034 мс** cold / **157 мс** hot (chapter cache hit); close **2400–2410 мс** | Round 12–13 |
| `external/reports/1ebc348/diagnostics.zip` (`b84bbcb`) | холодное открытие в прогоне поворотов — контекст, **не эталон open** | Раунд 16 |

Оговорка: «текстовый EPUB» из плана B3 в логи не попал — epub-сравнение
идёт по Sin City.

## Большой FB2 — «Техногенные катастрофы», I-серия (~200+ МиБ raw)

| Диагностика | Книга | Замеры | Разбор |
|---|---|---|---|
| `external/reports/archive/beta12/29a3422/diagnosticsB1.zip` | I9 | open-end **19 395 мс** cold / **357 мс** hot; full document **15 024 мс** (≈14.45 с — `Render()` crengine, fork-доля <10 %) | Round 10–11 |
| `external/reports/b05a179/diagnostics.zip` | I12 | этап п.1: cold **26 705 мс** / после удаления кэша **39 721 мс** / warm **348 мс** | Раунд 19 |
| `external/reports/archive/beta12/15e1ccf/diagnostics.zip` (заливка `e3633bd`) | I18 (212 МиБ) | после фиксов `15e1ccf`: сессия A **19.4 с** (первый холод), B **4.4 с** (warm в процессе), C **33.6 с** (после перезапуска приложения, `fingerprint reused=false`) | Раунд 22 |

β11-база для ×факторов: [beta11-run118-device-verdict](../archive/beta11/beta11-run118-device-verdict.md) —
A1 **57.4 с**, с dir-слоем **70.3 с** (тот же холодный I-открытие).

## Обычный FB2 — «FB2 со сносками», малый FB2, «Кысь»

| Диагностика | Книга | Замеры | Разбор |
|---|---|---|---|
| `external/reports/archive/beta12/29a3422/diagnosticsB3.zip` | малый FB2 (7115 зн.) | open **444 мс** cold / **158 мс** hot; close **2420 мс** | Round 12–13 |
| там же | «FB2 со сносками» (`118-1-HYBRID-A5.fb2`, 554 991 зн., 681 стр.) | open **2253 мс**, close **2942 мс** | Round 12–13 |
| `external/reports/archive/beta12/29a3422/diagnosticsB2.zip` | «Кысь» (`Толстая Татьяна - Кысь.fb2`) | close **2387 мс** | Round 13 |
| `external/reports/af54f94/diagnostics.zip` (B5) | «сноски» (`118-1-HYBRID-A5.fb2`) | open **2340** cold / **111** hot / **2772** (cache) / **111 мс**; close **2361 / 2307 мс** | Round 14b, [план B5](beta12-b5-verification-run.md) |

β11-база close: **1543–2107 мс** (источник числа — [план B5](beta12-b5-verification-run.md)).

## Правила сравнения

- Сравнивать только одинаковый класс книги и одинаковую метрику (cold↔cold,
  hot↔hot); книга и её объём — из `state.json`/событий, не по памяти.
- Новый прогон: добавить строку в соответствующую таблицу здесь же и обновить
  свод в плане (п.9); подробный разбор — новым раундом в
  [item3-debug-notes.md](item3-debug-notes.md).
- Не эталоны open (чтобы не путать): `22e866e` — повороты комиксов;
  `903c221` — комикс-коридор open ~3.0–3.1 с (см.
  [device-test-plan](../reports/beta12-device-test-plan.md));
  `54ca6e78` / `8824b3a` / `b24d951` и др. — шрифты, номера, accuracy-прогоны.
