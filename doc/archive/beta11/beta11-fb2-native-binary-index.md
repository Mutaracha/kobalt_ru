# FB2 binary separation: нативный компонент, этап1

## Реализовано

В канонический020 добавлен `src/publication/fb2_binary_index.{h,cpp}`;
060 регистрирует native test и source в desktop CMake, Kobo собирает source
своим recursive glob. Порядок8 слоёв и существующие reader paths сохранены.

`BinaryIndex` — worker-only C++/Qt building block. **Пока не выбран читателем**:
не снимает64MiB recognizer limit, не заменяет32MiB ResourceCache, не меняет DOM
или пагинацию текущего runtime. Не выдавать пакет этого этапа как исправление
открытия большой книги.

- Получает уже открытый/авторизованный QIODevice, а не путь; сам файлы/сеть
  не открывает. Caller поставляет cancellation/revocation predicate.
- За один проход сохраняет все исходные байты вне interiors binary, включая
  tags/IDs/hrefs; данные ресурсов не включаются в структуру.
- XML token scanner имеет64KiB block/tag bound, учитывает кавычки, comments и
  ограниченные CDATA. Базовый64KiB read не превращается в whole-book QByteArray.
- Binary проверяются strict streaming base64 decoder; сохраняются byte ranges,
  decoded size/hash и MIME. Decoded ресурсы не сохраняются в build-time RAM
  целиком. На запрос выдаётся только один bounded decoded QByteArray.
- Структура проверяется QXmlStreamReader: namespace/root/direct binary children,
  ID uniqueness, UTF-8 subset и XML validity. DTD/entities не раскрываются.
  Числовые character references внутри binary первоначальный компонент пока
  отклоняет; прежний reader importer от этого не меняется.
- Source identity — Publication fingerprint SHA256(LE64 length + full bytes).
  Без ожидаемого fingerprint компонент не публикует результат. Ошибка build
  оставляет наружную структуру/index пустыми.
- Перед readBinary исходный authorized device повторно хешируется. Resource hash
  сравнивается с построенным при index, поэтому изменение bytes того же размера
  не принимается за валидный ресурс. Cancel проверяется между ограниченными
  блоками и во время structure validation. Конкурентный writer/rename и lifetime
  будут отдельно связаны с production source generation; это не замена lease.

Параметризованные предохранители компонента:256MiB source,16MiB structure,
16MiB decoded resource,4096 resources и16384 ranges суммарно на все resources. Это ещё не
включённая новая runtime format policy. Целевой оригинал укладывается; уточнение
общего поддерживаемого набора потребует интеграционных fixtures.

## Native tests / CI

`tests/model/fb2_binary_index.cpp`, target `kobalt-fb2-binary-index-tests`,
CTest `model.fb2-binary-index`:

- exact projection bytes и неизменные inline markup/hrefs;
- ID lookup/repeated reads/MIME metadata, comments/CDATA/padding;
- malformed base64/nested content/duplicate IDs/unsupported encoding/DTD;
- source/structure/resource limits, missing/wrong inspection fingerprint;
- pre/mid cancellation, revoked read, same-size mutation;
- generated66MiB FB2 с11 binary, структура<4KiB, lazy decode одного ресурса.

Оригинал не входит в каждый тест. Новый workflow_dispatch input `large_fb2`
(default false) явно собирает7 частей в scratch и передаёт оригинал native test:
ожидаются203MiB source,501999 bytes структуры,188 ресурсов,159295729 decoded
bytes; три разнесённых ID читаются повторно из source. Это тест компонента,
не запуск Kobalt/Render. Никакие внешние книги/скрипты не исполняются.
Ручной dispatch этой интеграции вернул HTTP403. Для текущего code-изменения
добавлен явный opt-in marker `[fb2-original-index]` в commit message; это не
обход path allowlists: upload-only external commit по-прежнему не создаёт run.

Локально19 beta11 Python tests PASS; полный экспорт8 слоёв с SHA checks PASS,
новые source/test/CMake воспроизводятся побайтово. Локального Qt SDK нет.
Native/Qt5 CI нового компонента: **PASS**, source41a3ff57b6f7638fc8d895a0d17be6fd7f498b7a,
[CI47411763804](https://github.com/Mutaracha/kobalt_ru/actions/runs/47411763804).
Все4 jobs SUCCESS: audit50s, safety1m25s, Qt5 compile/package4m29s,
Linux focused native5m48s. Это не full native suite и не device acceptance.
Native index test прошёл generated66MiB fixture и явный original203MiB прогон;
CI notice подтверждает501999 bytes структуры,188 ресурсов и sampled lazy reads.
Все188 проверены/хешированы при bounded streaming build; на запрос повторно
прочитаны3 разнесённых ID. Это base64 decode, не bitmap/image decode или Render.
Никакие content assertions не отключены. Прежние промежуточные отказы ниже
superseded этим результатом; новый docs-only commit не меняет проверенный код.

## Следующая связанная дельта

После проверки компонента: bounded transport + #id native resolver до cover и
layout; корректные image dimensions; cold/full/background/preview и retained
fresh/rebind; поддержка старых cached DOM без cache version bump. Текущая
корректностная реализация readBinary повторно читает весь source на каждый
запрос — её нельзя напрямую использовать для каждого paint. Перед production
wiring нужен verified immutable source generation/descriptor и bounded
per-resource reuse, а не ослабление fingerprint до size/mtime.

Отдельно: полноценный decoded seek API/ресурсный cache, XML compatibility за
пределами UTF-8 subset, native page/pixel parity, memory measurement, затем
оригинал на Kobo. Время открытия не оценено; общие EPUB/prefix/сноски не менялись.


Первые CI:47408942720 остановлен на слишком широком запрете использования
commit message в workflow policy test; classifier не возвращался, разрешён
только явный fixture-step marker при неизменных path allowlists.47409445780:
audit/safety PASS, Linux configure потребовал зарегистрировать area label нового
native test. Добавлена reading area (не отключена проверка полноты labels).
Native итог фиксируется после успешного повторного прогона.

CI47410443646: Qt5 compile/package PASS, Linux выявил только Qt6 qsizetype/int
mismatch в opt-in test initializer list. Исправлен тип индексов (bounded resource
count); importer compile не был причиной этого отказа. Test выделен в QtCore-only
link для ранней проверки до renderer build, относится к integration lane120s,
поскольку читает generated66MiB, а не к fast30s. Все content assertions сохранены.


## Итог этапа1

Нативный компонент и его scoped CI завершены. Компонент намеренно не выбран
reader, поэтому установка созданного CI overlay **не исправит** открытие книги:
не предлагать этот пакет как device handoff задачи B11-LARGE-FB2. Следующий этап
остаётся source lifetime/reuse + binary resolver/точные dimensions, затем
Render/page/pixel parity и memory/device на оригинале. Большой вход не превращён
в обязательный fixture для каждого push; текущая проверка была явной opt-in.
