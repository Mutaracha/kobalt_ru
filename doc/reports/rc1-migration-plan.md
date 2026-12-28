# RC1 Migration Plan (beta 12 → v1.0-RC.1)

**Fork:** `Mutaracha/kobalt_ru` (Kobalt RU — FB2 + Russian localization fork)
**Target upstream:** `nicoverbruggen/kobalt` @ tag `v1.0-RC.1`
**Pinned commit:** `8fe1ec9f22a6c43fc76c897f30f24f827e156d05` (the tag object is
`6946393…`; the tag points at the same commit as `refs/heads/main` on
2026-12-28)
**Historical device baseline:** `288a2bdb7bb4019a6ee005e9c461b4933c4aa8cc`
(beta.12), series `platforms/beta12`, patch 070 **v14**. Current development
uses RC1 and [AGENTS-rc1.md](../../AGENTS-rc1.md), not the beta 12 tree.
**Date:** 2026-12-28
**Canonical RC1 status:** [`platforms/rc1/series.json`](../../platforms/rc1/series.json)
contains prepared `010-ru-localization`, `020-build-integration` (бывший 060) and
`030-reader-ui`; remaining layers are planned. Compilation has not been verified
locally (no toolchain). Older status lines in this plan and in
[`rc1-migration-journal.md`](rc1-migration-journal.md) are historical; use the
canonical series for current status. FB2 layers are planned as a container model
([`fb2-implementation-inventory.md`](fb2-implementation-inventory.md)); the
historical design is [`fb2-chapter-cache.md`](fb2-chapter-cache.md). Beta 12
remains the device baseline only until RC1 passes its own acceptance.

---

## 1. Executive summary

RC1 is **869 commits** ahead of beta.12. Outside `dependencies/` the tree grows
from 2 017 to 2 528 files: **+649 created, −138 removed, 847 changed**.

**No patch of the current series applies to the RC1 base.** `git apply --check`
fails on `010` already (`src/app/reader/controllers/text_presets_controller.cpp`
no longer exists, `src/assets/font_catalog.cpp` drifted); `020`–`070` fail the
same way. This is a re-base, like beta.11 → beta.12, not a fast-forward.

Re-target surface, measured against the pristine RC1 tree (see §3):

| | Файлов |
|---|---|
| Всего записей `diff --git` в семи патчах | 349 |
| Изменяют файлы, которые есть в beta.12 (upstream-файлы) | 254 |
| Из них **изменились** в RC1 (нужен перенос контекста) | **202 записи / 146 файлов** |
| Из них **переехали/удалены** в RC1 (нужен новый путь) | **36 записей / 34 файла** |
| Из них не тронуты (переносятся как есть) | 16 |
| Создаются самой серией (fork-файлы, переносятся без правки контекста) | 95 |

Машинная копия этих чисел (по патчам, по областям, карта переездов) —
[`platforms/rc1/migration.json`](../../platforms/rc1/migration.json).

The reader UI is the largest single risk: RC1 reorganized
`src/app/reader/{controllers,panels,views}` into
`src/app/reader/{navigation,sleep,settings,activity,window}`, and patch `030`
touches 40 drifted files plus 32 moved ones. The engine fork is the second:
33 files under `src/engine/blaze/crengine` changed upstream, and our
`koblaze*` hooks live in `lvtinydom.h/.cpp`, `lvdocview.*` and
`extensions/chapter_layout.cpp`.

## 2. What RC1 changes that matters to this fork

| Area | changed | added | removed | Consequence |
|---|---|---|---|---|
| `src/app/reader` | 46 | 239 | 100 | UI restructure (§4); `030` and `070` re-target |
| `src/engine/blaze/crengine` | 33 | 1 | 0 | engine fork hooks must be re-applied (`020`, `040`, `070`) |
| `src/engine/blaze/adapter` | 21 | 2 | 0 | `engine_document.*`, `reader_source.*`, `reader_slices.cpp` drifted |
| `src/reading` | 29 | 5 | 0 | session/navigator/header plumbing drifted |
| `src/publication` | 18 | 2 | 0 | `fb2_binary_*` context and CRC-32 layer (`040`, `050`, `070`) |
| `cmake/` | 37 | 13 | 1 | build integration (`060`) |
| `assets/` | 5 | 3 | 0 | `en.strings` drifted; `ru.strings` exists only in the fork |
| `tests/` | 242 | 156 | 5 | ports of `kobalt-fb2-chapters-tests`, header/footer, pewter |
| `platforms/kobo` | — | — | — | still the Kobo host; `src/hosts/standalone` is gone (folded into `src/app/reader/window/reader.cpp`) |

Дрейф по областям (уникальные файлы, которые патчи серии меняют и которые RC1
изменил): `tests` 29, `src/hosts` 22, `src/app` 20,
`src/engine/blaze/adapter` 15 (+9 в остальном `src/engine`), `src/reading` 10,
`src/publication` 9, `src/ui` 7, `assets` 4, `cmake` 4.

Structural moves our patches must follow (34 файла; полный список с новыми
путями — в `migration.json`, `measured.moved_files`):

- `src/app/reader/controllers/*` → `navigation/`, `sleep/`, `settings/`;
- `src/app/reader/panels/*` → `navigation/`, `activity/`;
- `src/app/reader/views/*` → `navigation/`, `sleep/`, `window/`;
- `src/app/reader/settings/debug_page.*` → `settings/pages/`;
- `src/hosts/standalone/reader.cpp` → `src/app/reader/window/reader.cpp`;
- `src/ui/controls/highlight_palette.h` → `controls/highlights/`;
- removed outright: `src/hosts/kobo/common/plain_publication.cpp`,
  `controllers/host_lifecycle_controller.*`, `ui/controls/{buttons.h,options.*,rows.cpp}`,
  `panels/activity_charts.cpp`.

## 3. Patch-by-patch re-target surface

Measured: every non-created `diff --git` entry of each patch, compared with the
pristine beta.12 tree (`codeload` tarball of `288a2bd`) and the pristine RC1
tree (`codeload` tarball of `8fe1ec9`).

| Patch | Записей | drift | moved | intact | новых | Что делать |
|---|---|---|---|---|---|---|
| `010-ru-localization` | 44 | 17 | 2 | 2 | 23 | сверить `manifest.json`, `font_catalog.cpp`, `bundled_fonts.cpp`; `text_presets_controller.cpp` переехал |
| `020-fb2-engine-core` | 68 | 40 | 0 | 2 | 26 | самый большой движковый кусок: `adapter/*` + `crengine/*` (12 файлов под креенжином) |
| `030-reader-ui` | 91 | 40 | 32 | 6 | 13 | новая раскладка `reader/{navigation,sleep,settings,activity,window}` |
| `040-fb2-binary-access` | 31 | 18 | 1 | 0 | 12 | `engine_document/source` + `publication/fb2_binary_*` |
| `050-fb2-gate-telemetry` | 31 | 21 | 0 | 0 | 10 | телеметрия по дрейфующим `reader.cpp`, `page_animation.cpp`, `native_progress.cpp` |
| `060-build-integration` | 24 | 22 | 0 | 1 | 1 | `cmake/*` (37 изменённых файлов), `assets/CMakeLists.txt` |
| `070-fb2-optimizations` | 60 | 44 | 1 | 5 | 10 | срезы/окна: `reader_slices.cpp`, `reader_source.cpp`, `chapter_layout.cpp`, `search_panel.cpp` |
| **Итого** | **349** | **202** | **36** | **16** | **95** | `moved` — записи; уникальных файлов 34 |

Порядок переноса — тот же, что у серии: `010` → `070`. Каждый патч
перегенерируется от базы «beta12-дерево RC1 + предыдущие патчи», как это
делалось для beta.12 (`prepare_source.py` + `git apply -R`), и его `sha256`
попадает в `platforms/rc1/series.json`.

## 4. Порядок работ

Профиль создаётся целиком, как `platforms/beta12`, и только после этого
регистрируется в `upstream.lock.json` — `scripts/prepare_source.py` проверяет
равенство `series.upstream == lock.commit`, поэтому «полупустой» профиль
сломает экспорт всех версий.

1. **Профиль.** `platforms/rc1/` = копия `platforms/beta12/`:
   `series.json` (`upstream` → `8fe1ec9f…`), `prepare_candidate.py`,
   `audit.py` (в нём заменить beta.11→beta.12 на beta.12→rc1),
   `README.md`, `migration.json`; патчи — `patches/010…070` (пока копии).
2. **Регистрация.** Запись `rc1` в `upstream.lock.json` (`repository`,
   `commit: 8fe1ec9f…`, `series`, `prepare`). `default` остаётся `beta11`, как
   и сейчас — рабочие команды всегда передают `--version` явно.
3. **База.** `python3 scripts/prepare_source.py --version rc1` →
   `build/source-rc1` (чистое дерево RC1).
4. **Перенос 010.** Скопировать `platforms/rc1/patches/010` на базу:
   `git apply --check`, затем `git apply`; разбирать по таблице §3 (drift 17).
   Перегенерировать патч от чистой базы, записать байты/`sha256`.
5. **Перенос 020–070** по одному: база = RC1 + все предыдущие патчи профиля.
   Для каждого — применить, поправить контекст, прогнать
   `git apply --check` на чистом дереве, перегенерировать, записать `sha256`.
   Движковые файлы (`020`, `040`, `070`) требуют отдельной сверки `koblaze*`:
   `lvtinydom.h`, `lvtinydom.cpp`, `lvdocview.h/.cpp`,
   `extensions/chapter_layout.cpp` — 33 upstream-изменения в `crengine`.
6. **Линии CI.** `rc1.yml` (текущий series verifier и prepared export),
   `rc1-desktop.yml` (выбранные fork tests), `rc1-build.yml` (qt5 package) по
   образцу beta12-линий: путь-фильтры `platforms/rc1/**`, `scripts/**`,
   `tests/**`, workflow, `upstream.lock.json`. `beta12-*` линии остаются
   историческими/device-базовыми до приёмки RC1.
7. **Гейты.** `python3 platforms/rc1/verify_series.py --report
   build/rc1-series-report.json` для текущей RC1-серии → desktop fork tests →
   qt5 device package → чеклист устройства. `platforms/rc1/audit.py` остаётся
   historical beta12→RC1 probe и не является текущим gate.
8. **Приёмка и переключение.** После зелёных гейтов и прогона на устройстве:
   `upstream.lock.json` `default` → `rc1` (или оставить `beta11` и требовать
   `--version rc1`); текущий workflow уже описан в `AGENTS-rc1.md`, а
   `AGENTS-beta12.md` и профили beta12 остаются историческими. Отчёты
   `doc/reports/beta12-*` остаются на месте.

## 5. Risks and decisions to take before starting

- **Engine fork first or last?** `020` carries the FB2 engine; if the RC1
  engine changed the block renderer, the `koblaze*` hooks and the slice/window
  machinery (`chapter_layout.cpp`, `reader_slices.cpp`) may need semantic, not
  textual, re-application. Do `020` early and build it before touching `030`.
- **`030` is the widest patch** (91 entries, 32 moved files). Porting it before
  `020`/`040` are stable means re-doing it; keep the order.
- **`assets/ru.strings` is ours** (RC1 has only `en.strings`): `010` creates the
  file, `050`/`070` modify it. Merging upstream `en.strings` changes into the RU
  catalogue is a separate review (`doc/reports/beta12-strings-translation.md`).
- **Tests**: upstream added 156 test files and changed 242. The fork's
  `kobalt-fb2-chapters-tests` must follow the new `tests/unit/app/reader/*`
  layout; the desktop lane runs it on every patch — port it together with `020`.
- **Two versions in flight**: beta 12 keeps receiving device fixes until RC1 is
  accepted. A fix that lands in beta 12 after the RC1 re-base starts must be
  replayed in the RC1 profile (`070` v14 is the last such fix for now); record
  it in the RC1 migration journal instead of editing both patches blindly.
- **Attribution rule** (upstream "Rules for forks", added in beta.12) is closed
  as not required for this fork (`FB2_FORK_PLAN.md`, «Attribution 090»); nothing
  to redo in RC1 unless upstream tightens it. Re-check the file
  `AGENTS.md`/`README.md` requirement on the RC1 tree before closing it again.

## 6. First commands when the re-base starts

```bash
# 1. pristine base
curl -sSL -o /tmp/rc1.tar.gz \
  https://codeload.github.com/nicoverbruggen/kobalt/tar.gz/8fe1ec9f22a6c43fc76c897f30f24f827e156d05
mkdir -p /tmp/rc1 && tar xzf /tmp/rc1.tar.gz -C /tmp/rc1 --strip-components=1
cd /tmp/rc1 && git init -q . && git add -A && git -c user.email=a@b -c user.name=c commit -qm rc1

# 2. what breaks, patch by patch
for p in platforms/beta12/patches/*.patch; do
  git apply --check "$p" && echo "CLEAN $p" || echo "FAIL  $p"
done

# 3. per-file surface (drift vs moved)
#    см. таблицу §3; сравнение с beta.12: codeload tarball 288a2bdb…
```

Когда профиль готов:

```bash
python3 scripts/prepare_source.py --version rc1  # RC1 + prepared RC1 layers
python3 platforms/rc1/verify_series.py --report build/rc1-series-report.json
# Historical beta12→RC1 probe (not the current-series gate):
# python3 platforms/rc1/audit.py --output build/rc1-audit
```

## 7. What is *not* in this plan

- Новая функциональность RC1 (если появится) — отдельным решением, после
  переноса серии.
- Открытые вопросы beta 12 (окно в 3 страницы, холодное открытие 36 с,
  прерванное открытие) остаются в [`FB2_FORK_PLAN.md`](../../FB2_FORK_PLAN.md) и
  закрываются на beta 12, если не требуют правки движка — тогда переносятся
  сюда.
- Дампы и отчёты: прогоны beta 12 лежат в
  [`external/reports/archive/beta12/`](../../external/reports/archive/beta12/README.md);
  RC1 получит свой каталог `external/reports/archive/rc1/` по тому же правилу.
