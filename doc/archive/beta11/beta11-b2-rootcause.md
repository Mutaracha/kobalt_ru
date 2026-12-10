# B2 Root Cause: dropSideDocuments() сбрасывает full_ на retained reopen

**Сборка:** CI run `48372424414` (commit `958f3540`, patch 068 diagnostics)
**Диагностика:** `external/reports/958f3540/diagnostics.zip` (commit `180ddfe`)
**Source_commit:** `958f3540` ✅
**4 открытия** (2 теста B2), 3 `full-document-ready`, **0 `full-document-reset`**

## Вердикт: root cause найден ✅

**`dropSideDocuments()` в `rebindResources()` безусловно сбрасывает `full_`.**

### Цепочка вызовов

```
runOpening
  bindResources (opening_job.cpp:101)
    state.retainedHit = ... (retainedHash == digest)
    engine->rebindResources(resources, sizes)   ← opening_job.cpp:155
      → dropSideDocuments()                     ← reader_source.cpp:629
        → full_.reset()                         ← reader_source.cpp:2281
        → building_.reset()
        → ahead_.reset()
        → kept_.clear()
  openRetained (opening_job.cpp:281)
    applyAppearance(job.saved, job.size)        ← restores slice layout
  background work
    prepareFullDocument()                       ← reader_source.cpp:2006
      full_ is null → rebuild → "Расчёт…"
```

### Почему 0 full-document-reset событий

`full-document-reset` логируется в `prepareFullDocument()` когда
`full_ && (key != fullKey_ || size_ != fullSize_)`. Но `full_` уже **null**
(сброшен `dropSideDocuments()` до вызова `prepareFullDocument`) → условие
`full_ &&` ложно → нет reset события → нет rebuild через reset path.

`prepareFullDocument` просто видит `full_` = null → перестраивает.

### Почему Test 1 (page turn) НЕ воспроизводит B2

```
Cold open (slice=True) → full_ built → full-document-ready (pages=658)
  → user turned page → go() adopts full_ via adoptLayout(*full)
    → *this = std::move(*full) → main document BECOMES full book (658 pages)
    → full_ is now null (moved out)
Close → retained session keeps main document (full book, 658 pages)
Reopen → dropSideDocuments() resets full_ (already null) → BUT main document
  IS the full book → no rebuild needed → pages show immediately → NO "Расчёт…"
```

### Почему Test 2 (no page turn) воспроизводит B2

```
Cold open (slice=True) → full_ built → full-document-ready (pages=658)
  → "Whole-book turn" (prepareFullDocumentTurn) prepares full_ but does NOT adopt
  → user closed WITHOUT page turn → main document stays slice (44 pages)
  → full_ exists separately, never adopted
Close → retained session keeps main document (slice, 44 pages)
Reopen → dropSideDocuments() resets full_ → null
  → prepareFullDocument() finds full_ null → rebuild → "Расчёт…"
```

### Доказательство: key/size стабильны

Все 3 `full-document-ready` события имеют **идентичные** key и size:
```
key=fa0bac40686d3f3b|{"dark_mode": false,"normalize_text_colors": true,"weight_steps": 0}
size=1264x1632
```
→ Нет settings drift, нет viewport diff. full_ теряется НЕ из-за mismatch,
а из-за `dropSideDocuments()`.

## Timeline (068 test)

### Test 1 — B2 NOT reproduced (page turn)

```
OPEN #1 (18:56:48) cold slice=True:
  full-document-ready 18:57:04 key=fa0bac40686d3f3b size=1264x1632 pages=658
  Whole-book turn 18:57:04 (prepareFullDocumentTurn)
  [user turned page ~18:58:07]
  Neighbour pages 18:58:07 loaded_pages=658 ← FULL BOOK adopted
Close 18:58:12

OPEN #2 (18:58:14) retained reopen:
  retained_book_hit=True model_prepare=-1
  Neighbour pages loaded_pages=658 ← FULL BOOK (retained)
  NO Full document work ← full_ not needed
  → pages show immediately → B2 NOT reproduced
```

### Test 2 — B2 REPRODUCED (no page turn)

```
OPEN #3 (18:59:12) cold slice=True:
  full-document-ready 18:59:26 key=fa0bac40686d3f3b size=1264x1632 pages=658
  Whole-book turn 18:59:26 (prepareFullDocumentTurn)
  [user did NOT turn page]
  Close 18:59:49 — main document still slice (loaded_pages=44)

OPEN #4 (18:59:56) retained reopen:
  retained_book_hit=True model_prepare=-1
  Neighbour pages loaded_pages=44 ← SLICE (retained)
  Full document START 18:59:58 ← REBUILD (full_ was reset)
  full-document-ready 19:00:05 from_cache=True ← rebuilt from cache
  → "Расчёт…" during rebuild → B2 REPRODUCED
```

## Фикс (патч 069): preserve full_ across rebindResources

**Проблема:** `dropSideDocuments()` сбрасывает `full_` вместе с `building_`,
`ahead_`, `kept_`. Но `full_` — это не side document (ahead/preview). Это
whole-book background document, построенный для текущей книги. Его не нужно
сбрасывать при rebind ресурсов той же книги.

**Решение:** в `rebindResources()`, сохранить `full_` (и `fullKey_`,
`fullSize_`) перед `dropSideDocuments()`, восстановить после. Side documents
(`building_`, `ahead_`, `kept_`) всё ещё сбрасываются — они держат старые
resource references. `full_` имеет свой source reference, независимый от
ResourceCache rebind.

```cpp
bool EngineDocument::rebindResources(const std::shared_ptr<ResourceCache> &resources,
                                     const QMap<QString, qint64> &sizes)
{
    // Preserve the whole-book background document: it was built for this
    // book and does not hold the resource access being rebound. Side
    // documents (ahead_, kept_, building_) do and must go.
    auto preservedFull = std::move(full_);
    auto preservedKey = std::move(fullKey_);
    auto preservedSize = fullSize_;
    dropSideDocuments();
    full_ = std::move(preservedFull);
    fullKey_ = std::move(preservedKey);
    fullSize_ = preservedSize;
    ...
}
```

**Эффект:**
- Test 2 (no page turn): full_ survives rebind → prepareFullDocument finds
  full_ ready → no rebuild → NO "Расчёт…"
- Test 1 (page turn): full_ was already null (adopted) → no change
- Warm path: full_ may not exist → no change
- Side documents still cleared → no stale resource references

**Риск:** `full_`'s source_ might reference old ResourceCache. Но для FB2,
`source_->fb2Binary` — отдельный BinaryDocument, независимый от ResourceCache.
Для EPUB spine, `full_` строится из того же source — rebind обновляет
`source_->resources`, `full_`'s source указывает на тот же `source_` →
обновляется автоматически.

## Связанные

- B2 verdict: `doc/reports/beta11-b2-b3-b4-verdict.md`
- 068 device test: `doc/reports/beta11-068-device-test.md`
- Scope: `doc/reports/beta11-b1-b2-b5-scope.md`
