# Standalone: FB2 для upstream RC1 вне серии

## Главный вопрос: FB2 в формате движка EPUB — возможно ли «1-в-1 как EPUB»?

**Да.** Движок upstream RC1 не «открывает ZIP», а читает
`ResourceCache` (имена + размеры + loader по именам) и парсит из него
EPUB-пакет в `DocFragment`-спайн (`src/engine/blaze/adapter/reader_source.cpp`,
`openSource` → `LVDocView::LoadDocument(container)` → `epubfmt.cpp`).
Markdown-провайдер в upstream уже доказывает, что поставщик ресурсов может
быть любым, лишь бы имена/размеры/байты совпадали с инспекцией.

Поэтому патч `001-fb2-epub-provider.patch` делает ровно это:

- новый `BookProvider` `fb2` с `Input::Epub` (не `Document`!): распознавание
  по расширению `.fb2` и media-type `application/x-fictionbook+xml`;
- конвертер FB2 → синтетический EPUB-пакет в памяти: `mimetype`,
  `META-INF/container.xml`, `book.opf` (+NCX), `stylesheet.css`, главы
  `indexNNNNN.xhtml` = верхнеуровневые секции, `footnotes.xhtml` =
  примечания одним **нелинейным** spine-элементом (`linear="no"`),
  `images/*` = декодированные `<binary>`;
- инспекция пакета — штатным `Publication::inspect` по сгенерированному
  (stored) ZIP: имена, размеры и фингерпринт те же алгоритмы, что у EPUB;
- endpoint отдаёт ресурсы через обычный `ResourceCache` с `Format::Epub`.

Дальше ветвлений по формату нет вообще: окно глав, кеш
разобранного документа (`ldomDocCache` по фингерпринту пакета), позиции
`DocFragment`, поиск, оглавление из NCX, межглавные ссылки и возврат из
примечаний (`epub:type="noteref"`) — всё это путь EPUB 1-в-1. Проверка
этого — тест `engine.fb2-provider`: открытие через провайдер →
`showSpineItems` окно → переход в примечания и назад → поиск →
`saveDocumentCache` → переоткрытие из кеша с восстановлением позиции.

## Где «1-в-1» не буквально (честные границы v1)

- **Материализация.** Весь FB2 читается в память (лимит 128 МиБ) и весь
  сгенерированный пакет тоже (лимит 256 МиБ — общий лимит upstream).
  Окно глав экономит работу движка, но не чтение исходника. Ленивая
  версия — это beta12 `BinaryIndex` + байтовые диапазоны глав (слои
  050/060/080 серии), ради неё spike и затевали.
- **Гранулярность глав** — верхнеуровневая секция. Плоская книга без
  секций станет одной главой (для EPUB это легально, но chapter-mode
  вырождается); синтетическое разбиение по ~64 КБ — доработка серии.
- **Позиции** — EPUB-позиции сгенерированного пакета. Они стабильны,
  пока стабилен конвертер: смена правил генерации = bump
  `cacheVersion` провайдера (уже `fb2:1` в ключах кеша хоста), старые
  сохранённые места при этом не мигрируются.
- **Примечания** — один non-linear spine-элемент, а не inline-aside
  footnotes, как у некоторых EPUB. Поведение читалки (переход/возврат,
  превью ссылки) — upstream-EPUB; форковый popup из beta12 патч не тащит.
- **Кодировки** транскодируются в UTF-8 при конвертации (текст тот же,
  байты другие) — иначе сгенерированный XHTML не был бы валидным EPUB.
- **Отказы** контролируемые: битый XML, не-FB2 корень, дубли `id`,
  коллизии имён бинарей, превышение лимитов — ошибка открытия, а не
  «угадай страницу». Неизвестная инлайн-разметка сохраняет текст.

## Применение и проверка

Патч накладывается на **чистый** upstream `v1.0-RC.1`
(`8fe1ec9f22a6c43fc76c897f30f24f827e156d05`, пин в `upstream.lock.json`)
и не требует слоёв 010–030:

```bash
git apply platforms/rc1/standalone/001-fb2-epub-provider.patch
```

CI: workflow `rc1-fb2-standalone.yml` собирает pristine-RC1 + патч в
linux-контейнере и гоняет `kobalt-fb2-provider-tests`
(`ctest -R '^engine[.]fb2-provider$'`) плюс регрессию реестра провайдеров
(`model.local-resources`).

**Доказательство (30.12.2026):** run
[`52852617165`](https://github.com/Mutaracha/kobalt_ru/actions/runs/52852617165)
на `01d93337` — pristine RC1 + этот патч собирается, `engine.fb2-provider`
и `model.local-resources` зелёные. Тест покрывает форму пакета,
windows-1251 → UTF-8, preview (титул/автор/обложка), окно глав,
переход в примечания и назад, поиск, сохранение parsed-book кеша и
восстановление сохранённой позиции из кеша при переоткрытии.

## 002: слой 050 — потоковый индекс юнитов (`002-fb2-unit-index.patch`)

Поверх 001 ложится `002-fb2-unit-index.patch` — `UnitIndex`
(`src/publication/fb2_unit_index.{h,cpp}` + `crc32.h`): один потоковый проход
по источнику без DOM и без материализации книги. Собирает границы юнитов
(фронт-материя, главы, прочие тела), секции примечаний (включая русские имена
тел), метаданные (title-info с fallback на src-title-info, publish-info),
карту `id → юнит`, диапазоны `<stylesheet>`, сегменты `<binary>` с точными
декодированными размерами (SWAR-классификация алфавита без декодирования) и
счётчики оценки страниц. Отпечаток источника — CRC-32 (длина+байты) побочным
эффектом того же прохода; скан брекетится identity файла и пинит дескриптор.
Верификация бинарей отложена: `verifyAll()` идёт по возрастанию смещений,
`readVerified()` декодирует по требованию и сверяет CRC-32.

Статус на этом шаге: worker-only компонент (как `BinaryIndex` в beta12-020) —
открытие книги его ещё не использует, конвертер 001 работает как раньше.
## 003: подключение индекса к провайдеру (`003-fb2-indexed-provider.patch`)

Поверх 001+002 `003-fb2-indexed-provider.patch` переводит конвертер на
индексный путь (вход слоя 060): preview строится из индекса (обложка
декодируется только из своего диапазона `<binary>`, отпечаток — CRC-32
binding скана), главы рендерятся из диапазонов юнитов фрагментным парсером
с upstream XHTML-сущностями вместо DOM всей книги, изображения пакуются
только referenced + cover и читаются `readVerified` по сохранённым
диапазонам. Заголовки/авторы в индексе декодируются со сниффленной
кодировкой источника (с тем же fb2cng-guard). `dc:identifier` —
`urn:kobalt:fb2:` + hex CRC-32 binding (директива пользователя: CRC-32
вместо SHA-256 на FB2-собственных отпечатках). Неиспользованное поведение
001 (полное чтение файла, пакет всех `<binary>`, SHA-256 preview) заменено
полностью; публичный `buildPackage(QByteArray)` сохранён для тестов.

Тест `model.fb2-unit-index` гоняется тем же standalone-workflow после
применения всех патчей.

**Доказательство (30.12.2026):** run
[`52865531556`](https://github.com/Mutaracha/kobalt_ru/actions/runs/52865531556)
на `efc7eab0` — pristine RC1 + 001 + 002 + 003 собирается, все три теста
зелёные, включая engine-путь 001 (preview из индекса, окна глав, сноски с
backlink, поиск, document cache) на новом индексном пути конвертера.

**Доказательство (30.12.2026):** run
[`52860603282`](https://github.com/Mutaracha/kobalt_ru/actions/runs/52860603282)
на `833010ce` — pristine RC1 + 001 + 002 собирается, `engine.fb2-provider`,
`model.local-resources` и `model.fb2-unit-index` зелёные. Тест индекса
покрывает секции/фронт/плоскую книгу, русские тела примечаний, payload с
комментарием и CDATA внутри, CRC-32-верификацию (`abc` → `c2412435`),
битый алфавит, дубли id, DOCTYPE с сущностями, смену поколения источника
и 500-секционную книгу.

## 004: устойчивость к реальному корпусу (`004-fb2-robustness.patch`)

Поверх 003 — дешёвые доработки аудита до переноса в серию: неизвестные
именованные сущности и голые `&` деградируют главу вместо отказа книги
(P1-18 остаток); дублирующиеся `id` по политике P3-18 (дубли spine-якорей —
отказ, внутренних — первый выигрывает); битые абзацы с блочными детьми
расплющиваются во flow (P1-9); висячие/пустые ссылки теряют мёртвый якорь,
сохраняя текст (P2-13); `dc:publisher` и ISBN-идентификатор из
`publish-info` в OPF (P2-14); числовые метки сносок из ведущего числа текста
примечания (P2-15); индекс из preview переиспользуется при открытии по
identity файла — один скан вместо двух (§7.3), `readVerified` сериализован
мьютексом на общем индексе. Тестовые дорожки `robustnessChecks` в
`engine.fb2-provider`: DOCTYPE+сущности, дубли, битый абзац, висячая ссылка,
политика бинарей (referenced-only + битый base64→alt), fallback метаданных,
windows-1251 preview, цифровая метка сноски.

## 005: структура тела (`005-fb2-structure.patch`)

Поверх 004: плоская книга без секций помечается в индексе `synthetic` и
режется конвертером на spine-файлы по ~64K символов рендера (P2-11);
безымянные секции-обёртки без `id` вливаются в предыдущий файл вместо
пустых spine-элементов (P2-12); поздние несносочные тела (`other`) — non-linear
spine-элементы (P1-7 остаток). Карта `unit → file` в конвертере учитывает
слияния и нарезку при разрешении кросс-ссылок. Дорожки `structureChecks`:
плоская книга на 3+ файла, слияние безымянной секции, русские примечания,
non-linear appendix.

**Доказательство (30.12.2026):** runs
[`52867966645`](https://github.com/Mutaracha/kobalt_ru/actions/runs/52867966645)
(004 на `18c116df`) и
[`52868531180`](https://github.com/Mutaracha/kobalt_ru/actions/runs/52868531180)
(005 на `2f109c11`) — pristine RC1 + 001…004/005 собирается, все три теста
зелёные, включая новые дорожки `robustnessChecks`/`structureChecks`.

## 006: float-семантика сносок (`006-fb2-float-footnotes.patch`)

Поверх 005 (аудит P2-21): тело каждой сноски в `footnotes.xhtml` излучается
как `<aside class="section fb2-note" epub:type="footnote" id="…">…</aside>`
вместо обычного section-div. Ссылка (`epub:type="noteref"`, href в
`footnotes.xhtml#id`) сохраняется; сгенерированный backlink и его `↩` больше
не создаются — это нужно для совпадения с reference EPUB. Не хватало
типизированного тела — движок собирает in-page сноски только с элементов
`epub:type="footnote"`/`doc-footnote`, без этого работал лишь переход в
раздел примечаний. FB2-only CSS в generated package задаёт для in-page
сноски текст `0.64rem`, номер `0.512rem`, superscript и `margin-right:0.5em`;
обычный publisher EPUB не затрагивается. В fb2cng это режим `float` для
EPUB3; перенумерация `floatRenumbered` не реализуется. Тест проверяет
aside-разметку, отсутствие back-arrow и computed sizes; поведение на device
при включённых in-page сносках — отдельная приёмка.

**Доказательство (31.12.2026):** run
[`52959284973`](https://github.com/Mutaracha/kobalt_ru/actions/runs/52959284973)
(006 на `e42e2a6`) — pristine RC1 + 001…006 собирается, все три теста
зелёные, включая aside-ассерт в `engine.fb2-provider`.

## Куда встраивать в серию

После обкатки на чистом upstream наработки переезжают в каноническую
серию RC1 (`platforms/rc1/patches/`), в нумерации серии:

| Слой серии | Что берём из standalone |
|---|---|
| `050-fb2-engine-core` | провайдер + конвертер (этот патч), но источник — потоковый индекс глав вместо чтения файла целиком |
| `060-fb2-binary-access` | ленивая отдача `images/*` по диапазонам `<binary>` (beta12 BinaryIndex/CRC), без материализации |
| `070-fb2-gate-telemetry` | телеметрия конвертации/отказов, признак `fb2-split` на время обкатки |
| `080-fb2-optimizations` | синтетические куски плоских книг, стабильные `chNNN.fb2#…` на границе сохранённых позиций, RU-строки ошибок (слой 010) |

Слои 010 (RU), 020 (сборка), 030 (UI) бета12-серии этим не затрагиваются:
standalone-патч не добавляет ни строк интерфейса, ни UI, а в серию
интегрируется после 030, перед 040-comics-epub, как фундамент FB2.


## Canonical RC1 series layers 050-100 (2026-12-31)

This standalone chain was folded into the canonical series by regeneration
(no hand edits to patch content): pristine RC1 + 010 + 020 + 030, then
standalone 001-006 applied on top, shared registration files
(`tests/regressions.cmake`, `tests/areas.cmake`) merged by hand so the series'
`fork_update_guard` and UI-test entries are preserved. The resulting canonical
patches are `platforms/rc1/patches/050-fb2-epub-provider.patch` (from 001) ...
`100-fb2-float-footnotes.patch` (from 006). FB2-owned source/test paths in the
canonical generation tree are byte-identical to the standalone final tree
(`9113edb6`); the full chain pristine→010→020→030→050…100 was applied to a
clone and compared with the generation tree (`CHAIN_IDENTICAL`). The planned
comics layer was renumbered `040-comics-epub` → `110-comics-epub` to keep the
prepared prefix contiguous. `series.json`/`migration.json` pins refreshed;
script tests updated.

## Qt5 device-build compatibility (2026-12-31)

The first canonical-series Qt5 device build (run `52960069238` on
`976fe2313`) failed at compile time: layer 003/070 had switched decoding to
`<QStringDecoder>`, which does not exist in Qt5 (the desktop lane builds
against Qt6, so the standalone chain stayed green). Both decode sites
(`fb2_epub.cpp` `decodeBytes`, `fb2_unit_index.cpp` `decodeText`) and their
includes now carry a `QT_VERSION >= 6.0.0` guard with a Qt5 `QTextCodec`
branch (unknown encoding name or conversion failure falls back to UTF-8,
mirroring the Qt6 branch). The fix was amended into layer 003 (standalone)
and layer 070 (canonical) and patches 003-006 / 070-100 regenerated in both
chains; final-tree diffs against the pre-fix trees are exactly the two
guarded hunks, and canonical↔standalone FB2-path identity is preserved.
Applied chains were re-verified against fresh pristine checkouts
(`CANON_CHAIN_IDENTICAL`, `STANDALONE_CHAIN_IDENTICAL`).
Follow-up the same day: with decoding fixed, the Qt5 build next failed on
ambiguous `QByteArray::operator[]` for `qint64` indexes (Qt5 exposes both
`int` and `uint` overloads; Qt6 has a single `qsizetype` one). All FB2
`QByteArray` indexing by computed offsets (`bytes`/`head` UTF-8 scans,
`token[i]` in tag parsing, `block[i]`/`block[pos]` in the streaming scan)
now casts the index to `int`. Amended into layers 002 and 003 (standalone)
and 060 and 070 (canonical); patches regenerated in both chains and
re-verified on pristine clones (`CANON2_IDENTICAL`, `STAND2_IDENTICAL`),
FB2-path identity between chains preserved.
Second follow-up: the next Qt5 round exposed a missed `token[i++]` cast site
and a GCC 4.9 `std::pair::swap` defect (`std::sort` over
`std::vector<std::pair<qint64, QString>>` in `verifyAll`). The pending list
now uses a local `PendingBinary` ordering struct with the same
lexicographic order. Amended into layer 002 (standalone) and 060
(canonical); chains regenerated and re-verified (`CANON3_IDENTICAL`,
`STAND3_IDENTICAL`).
Canonical-transfer CI evidence (2026-12-31): on repo commit `83232c67f` all
four RC1 lanes are green — RC1 migration (audit gate) `52962997908`, RC1
desktop tests `52962997918`, RC1 build (qt5 device package) `52962997937`,
RC1 FB2 standalone `52962997881`. The Qt5 device build needed the three
compatibility rounds above (QStringDecoder guard, int index casts,
GCC 4.9 pair::swap avoidance); desktop/Qt6 code paths are unchanged by
them. No Beta12 workflow ran for this commit: beta12.yml,
beta12-desktop.yml and beta12-build.yml lost their push/pull_request
triggers the same day (`73965ba87`, manual dispatch only) after firing on
shared `scripts/**` inputs during RC1 work.

## Canonical layer 110-fb2-kobo-routing (2026-12-31, canonical only)

On-device testing of the folded series showed a tap on an `.fb2` book opens
Nickel's stock reader, not Kobalt: the Kobo host route rejected FB2 volumes
before the provider ran (Nickel MimeType strings outside the provider table,
plus archive inspection of a non-ZIP XML file in `bookRoute`). Canonical
layer `110-fb2-kobo-routing` fixes host routing (`readerBookFormatSupported`
suffix fallback, `bookRoute` suffix resolve + provider-inspection fallback)
with coverage in `platform.nickel-book-menu`. The standalone chain is
desktop-only and has no Kobo host routing, so it is unchanged; the
canonical↔standalone FB2-path identity is unaffected. Planned comics moved
`110-comics-epub` → `120-comics-epub`.
CI evidence for layer 110 (2026-12-31, repo commit `880f96e8f`): RC1 desktop
tests `52977754216` success (including `platform.nickel-book-menu` FB2 routing
asserts and the pre-existing PDF/native and plain-EPUB asserts), RC1 Qt5 build
`52977754344` success, FB2 device checks `52977754249` success. Two narrowing
rounds were needed: suffix rescue initially broke mime precedence for a
PDF-typed `.epub` volume, then an extra native supports() probe broke the
menu test's provider-call counter; the final rule rescues only Local routes
to the `fb2` provider when no provider claims the stored MimeType.

## FB2 device-check and float-note refinement (2026-12-31)

Commit `64cc2a76` fixes the first production-device retest without changing
the layer-110 routing rule. Inherited `paging`/`toc` template steps now open
`fb2check` instead of `benchmark`; the notes scenario holds the converter's
numeric reference label `1`. Standalone 006 and canonical 100 render the note
title as an inline label and keep the generated backlink in the note's text
flow, rather than as separate block elements in the float panel. The
standalone/canonical FB2 files remain byte-identical and fresh apply-chain
checks passed.

CI on `64cc2a76`: series `52988771349`, desktop `52988771354`, Qt5 package
`52988771262`, production device checks `52988771198`, and standalone
`52988771211` are all successful. The new device package is
`Kobalt-ru-rc1-fb2-device-checks-UNVERIFIED-64cc2a7654919f3553695c26846ae67c1674c4e9`
from run `52988771198`. Physical-device acceptance is still **UNVERIFIED**;
see [the retest report](../../doc/reports/rc1-fb2-device-retest-2026-12-31.md)
for the required on-device checks and screenshot.