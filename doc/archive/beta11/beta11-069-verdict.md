# Вердикт 069: B2 fixed — full_ preserved across rebindResources

**Сборка:** CI run `48383415257` (commit `b872f7a5`, patch 069)
**Диагностика:** `external/reports/b872f7a5/diagnostics.zip` (commit `66d713e`)
**5 открытий**, 2 `full-document-ready`, **0 `full-document-reset`**, 0 ошибок

## Вердикт: B2 FIXED ✅

Пользователь: «проверил, исправлено»

### Подтверждение из логов

**OPEN #1** (cold, slice=True): full-document-ready (key=fa0bac40686d3f3b,
size=1264x1632, pages=658). Close БЕЗ page turn.

**OPEN #2** (retained reopen, 19:44:56): `retained_book_hit=True`.
Full document work: `completed=True` мгновенно — **full_ preserved, не rebuilt**.
0 `full-document-reset` событий.

**OPEN #4** (cold, slice=True): full-document-ready (same key/size, pages=658).
Close БЕЗ page turn.

**OPEN #5** (retained reopen, 19:46:53): `retained_book_hit=True`.
**NO Full document work** — instant (full_ preserved, no rebuild needed at all).

### Сравнение до/после фикса

| | До 069 (958f3540) | После 069 (b872f7a5) |
|---|---|---|
| Retained reopen (no page turn) | «Расчёт…», Full document rebuilt | страницы сразу, full_ preserved |
| `full-document-reset` events | 0 (full_ lost via dropSideDocuments, not via reset path) | 0 (full_ NOT lost) |
| `Full document` work on reopen | completed=False → rebuilt (~5-8с) | completed=True мгновенно ИЛИ нет rebuild |

### Root cause recap

`dropSideDocuments()` в `rebindResources()` безусловно сбрасывал `full_`.
Фикс 069: preserve `full_`, `fullKey_`, `fullSize_` через `dropSideDocuments()`.
Side documents (building_, ahead_, kept_) всё ещё сбрасываются.

### 0 ошибок, 0 crash ✅

Ни одного error/fatal/crash/reject события в логе.

## Связанные

- B2 root cause: `doc/archive/beta11/beta11-b2-rootcause.md`
- 069 device test: `doc/reports/beta11-069-device-test.md`
- 068 diagnostics: `doc/reports/beta11-068-device-test.md`
- B2+B3+B4 verdict: `doc/archive/beta11/beta11-b2-b3-b4-verdict.md`
