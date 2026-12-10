# Большая FB2: подтверждённые барьеры до вёрстки

## Уточнение после binary-separation эксперимента

[Host-прототип](beta11-fb2-binary-separation.md) подтвердил отделимость188 ресурсов
без изменения XML-структуры/ссылок:501999 bytes структуры против203MiB исходника.
Следующий кандидат — binary-aware file-backed import/resolver, а не только
поток всего XML в прежний DOM. Это уточняет следующий этап ниже, не отменяет
подтверждённые64/32MiB барьеры. Runtime-пагинация ещё не проверена.

## Статус и источник

**Source diagnosis complete; implementation/device validation pending.**
Проверен полный экспорт8 слоёв beta11 из9cf5990 на pinned9f74370f с проверкой
SHA-256 патчей. Runtime под исследованием53cd563b / build100079; продуктовый код
этим исследованием не менялся. На host нет cmake/qmake/Qt SDK/docker, native
открытие, image decode и peak RSS не запускались. Пользователь сообщил отказ;
ни OOM, ни crash по этому сообщению не установлены.

Вход: один XML212896551 bytes из семи оригинальных zip-частей.
[Воспроизводимый host-probe и результат](../../external/reports/large-fb2/README.md).
Проверка ZIP/CRC, XML и SHA-256 повторена. Никакие пользовательские ресурсы или
содержимое книги не отправлялись во внешние службы.

## 1. Raw FB2 не распознаётся при размере больше64MiB

Канонический слой020, `src/publication/publication_fb2.cpp`, `inspectFb2`:

```cpp
if (length >= 32 && length <= qint64(maxBytes)) {
    // probe head, hash all bytes, create single virtual member
}
return Fb2Inspection::NotMatched;
```

`Publication::maxBytes` =64*1024*1024 в publication.h. Исследуемый файл больше
лимита более чем втрое. Файловый `Publication::inspect(QIODevice&)` вызывает
inspectFb2; при NotMatched переходит к ZIP directory parser. Это XML, а не ZIP.
Для данного оригинала recognizer недостижим **по условию размера**, независимо
от количества памяти и качества image decoder. Это достаточное объяснение
отказа текущего source-пути для восстановленного raw FB2; конкретный device-log
и установленный runtime ещё не сверены.

Отдельный memory путь `Publication::inspect(QByteArray)` сразу возвращает
unsupported_publication_size при >64MiB. Оба пути не доходят до полного parse
этой книги. Не нужно называть этот отказ OOM.

## 2. Простое снятие64MiB обнаружит второй барьер32MiB

FB2 представлен виртуальным `__kobalt_document__.fb2` — **всем XML**, не отдельным
изображением. Kobo publicationSource сейчас plainPublicationSource, затем
openLocalPublication/localResourceFactory. Для FB2 local loader вызывает
fb2::transferFile и читает по64KiB, но sink передаёт их ResourceCache.

EngineDocument::openResources создаёт ResourceContainer. В OpenStream виртуальный
FB2 не font и не deferred image: вызывается resources->size(key). Этот вызов
загружает **весь ресурс** через ensure до возврата размера/ResourceStream.
ResourceCache::budgetBytes=32MiB; ensure ограничивает limit этим бюджетом и при
следующем блоке сверх лимита возвращает Failure::Limit. XML203MiB в него не входит.
Поэтому название «stream» и bounded chunks не означают bounded-memory доступ
к книге произвольного размера. Источник заранее читается целиком в cache blocks.

Это source-доказательство следующего барьера, не выполненный native-эксперимент
с уже снятым64MiB. Увеличивать оба глобальных бюджета до256MiB нельзя: это меняет
EPUB и живую память устройства, не устраняет копии и не доказывает открытие.

## 3. Дополнительные важные границы

- FB2 Hybrid выбирает fb2StartupSlice **после LoadDocument** и получения DOM.
  Текущий prefix ограничивает первый layout, не первичный XML/base64 import.
  Его tuning не устраняет оба найденных барьера.
- В retained-opening `reading/opening_job.cpp::readable` вызывает readBounded
  на виртуальном FB2 с cache budget. Исправить только cold stream недостаточно:
  повторное открытие должно проверять доступ без materialize всего203MiB.
- fb2::transferFile имеет общий deadline5s. Если оставить полную передачу,
  на медленном носителе это отдельный возможный отказ. Для текущего файла он
  ещё не доказан; не снимать timeout глобально.
- CREngine уже содержит LVBase64NodeStream: он читает base64 узла по мере
  обращения. Нельзя объявлять отсутствие lazy binary decode и писать второй
  decoder без проверки. При этом base64 уже находится в DOM; его объём и пик
  XML import ещё предстоит измерить. Точная память не равна сумме RGBA всех image.
- Полный hash raw FB2 при inspection уже потоковый по64KiB; сохранить проверку
  содержимого, не заменять fingerprint только длиной/mtime ради скорости.

## Минимальный следующий этап реализации

Выбранное направление для B11-LARGE-FB2 — **file-backed seekable raw-document
access**, не секционная модель и не увеличение общего ResourceCache budget.
Ещё не реализовано. Нужна связанная дельта, а не только поднятие ограничения:

1. Отдельная bounded policy распознавания file-backed FB2; memory/EPUB limits
   не расширять автоматически. Определить поддерживаемый предел после проверки
   размеров типов/парсера; не вводить «безлимитный» импорт.
2. Передать движку FB2 через рабочий QFile/seekable reader без предварительного
   whole-resource cache. Доступ только по уже разрешённому пути и lease,
   не произвольный fopen в renderer; lifetime на engine worker, no GUI I/O.
3. Проверять revocation/cancel при чтениях, ошибку/short read/размер и смену файла;
   связать открытый descriptor с проверенной fingerprint generation. Не считать
   одну длину достаточной защитой, не обходить freshness при fresh/rebind.
4. Изменить retained readability probe для такого доступа, сохранить отказ при
   отозванном разрешении. Не выдавать работу из старого доступа за новый endpoint.
5. До handoff пройти generated boundary32/64MiB, seek/end/short read, замену файла,
   same-size mutation, lease revoke, close/cancel, retained reopen, cached layout,
   FB2 notes/IDs, EPUB resource parity. Большие тесты должны быть sparse/generated,
   а не копировать оригинал в каждый compile job.
6. Явный opt-in прогон оригинала: cold/Hybrid/full/reopen, читаемый первый кадр,
   изображения/TOC/позиция и измеренный peak RSS. Если после снятия preflight/cache
   барьеров пик DOM слишком велик — отдельно lazy binary storage/index, затем
   при необходимости секционная модель. Успех не обещается заранее.

**Не выполнено:** runtime-исправление, native regression, CI новой реализации,
проверка открытия оригинала на Kobo и измерение памяти. Без этих результатов
не выдавать новый пакет как исправляющий книгу. От пользователя пока не нужен
повторный прежний sleep/notes тест: это другой дефект.
