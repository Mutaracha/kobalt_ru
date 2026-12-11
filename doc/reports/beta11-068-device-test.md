# Тест 068: B2 root cause — full-document-reset diagnostics

**Сборка:** CI run `48372424414` (commit `958f3540`), SUCCESS
**Артефакт:** `Kobalt-ru-beta11-candidate-qt5-UNVERIFIED-958f3540...` (48 МБ)
**Overlay:** `Kobalt-ru-beta11-reader-library-qt5-958f3540...` (7 МБ)
**Run URL:** https://github.com/Mutaracha/kobalt_ru/actions/runs/48372424414
**Патч:** `068-full-document-reset-diagnostics` (30-й в серии до консолидации → теперь в **065-fb2-defect-fixes**, 18-й)

> Скачайте вручную (Azure blob не доступен из sandbox).

## Что добавляет 068

Diagnostics-only патч, без изменения поведения. Две точки логирования:

1. **`full-document-reset`** — когда `prepareFullDocument()` сбрасывает `full_`:
   - `key_match`: совпадает ли `fullDocumentKey(settingsState())` с `fullKey_`
   - `size_match`: совпадает ли `size_` с `fullSize_`
   - `full_key` / `live_key`: хеши для сравнения
   - `full_size` / `live_size`: "WxH" для сравнения
   - `fb2_startup_slice`: bool

2. **`full-document-ready`** (расширен) — когда `full_` построен:
   - добавлены `key` и `size` к существующим полям (pages, from_cache, parks)

Сравнивая `full-document-ready.key/size` (build-time) с
`full-document-reset.full_key/full_size` (reset-time), найдём точный flipper:
поменялся ли key (settings drift) или size (viewport diff).

## Тест — повторить B2 сценарий

Тот же сценарий что воспроизвёл B2 в 5131f8b3 (OPEN #8 → #9):

1. **Clear caches** → открыть свежий Hybrid FB2 **без сохранённой позиции**
   (чтобы `slice=True`)
2. Дождаться `full-document-ready` (footer показывает реальные страницы, не «Расчёт…»)
3. **Закрыть книгу**
4. **Retained reopen** той же книги (close → сразу reopen из recent, без выхода в библиотеку)
5. Наблюдать «Расчёт…» (B2 воспроизвёлся)
6. **Приложить логи** (`events.jsonl` + `events.jsonl.previous`)

## Что искать в логах

```
full-document-ready: key=XXXX size=W1xH1     ← build-time (OPEN #8)
full-document-reset: full_key=XXXX live_key=YYYY full_size=W1xH1 live_size=W2xH2  ← reset (OPEN #9)
```

**Анализ:**
- Если `full_key != live_key` → **settings drift**: какой setting изменился?
  (key = estimateKey + dark_mode/weight_steps/normalize_text_colors)
- Если `full_size != live_size` → **viewport diff**: job.size отличается от
  build-time size_ (chrome/header/footer difference?)
- Если оба → оба фактора

Сравните `full_key` из `full-document-ready` с `full_key` из `full-document-reset`:
они должны совпадать (это stored fullKey_). `live_key` из reset — новый key,
который отличается. `live_size` — новый size, который отличается от `full_size`.

## P0

`source_commit` в `startup` диагностике начинается с `958f3540`.

## Связанные

- B2 verdict: `doc/archive/beta11/beta11-b2-b3-b4-verdict.md`
- Scope: `doc/archive/beta11/beta11-b1-b2-b5-scope.md`
