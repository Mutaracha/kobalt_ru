# Beta 12: CRC-32 для layoutFontChecksum() и kobalt-system-sha256

**Статус (17.12.2026): ВЫПОЛНЕНО по коду** — проверено на экспорте серии
`55782a73`. `layoutFontChecksum()` и `systemFontIdentity()` живут в
`src/engine/blaze/adapter/font_checksum.h` (патч 020); identity-цикл
`initializeFonts()` вызывает `systemFontIdentity(path)` →
`kobalt-system-crc:<size>:<crc>`; `layoutFontDigest()` смешивает манифестный
SHA-256 (bundled, `verifiedFontDigests`) и CRC-32+size (остальные).
`kobalt-system-sha256:` в src/ и tests/ отсутствует. Тесты
`tests/unit/engine/font_checksum.cpp` (префикс, точное значение, имя-независимость,
чувствительность к содержимому, отсутствующий файл) зарегистрированы в
`tests/regressions.cmake` (engine/font_checksum). Тест подключён в CI
beta12-desktop: цель `kobalt-font-checksum-tests` в сборе и `ctest -R
engine[.]font-checksum`. Открытой остаётся только
device-валидация: identity `kobalt-system-crc:` и инвалидация шрифтового кэша
при смене identity (`beta11-device-test-checklist.md`, пп. 104/175).

Ниже — исходное описание задачи (контекст для истории).

## Контекст

Upstream develop (90fabd0d) заменил SHA-256 на CRC-32+size в `layoutFontChecksum()`
— per-font-file хеше для инвалидации кэша страниц. Наш код на beta.11 всё ещё
использует SHA-256 в двух местах:

1. `layoutFontChecksum()` — не существует как отдельная функция в beta.11;
   хеш встроен в `layoutFontDigest()` как `QCryptographicHash(Sha256)`.
2. `kobalt-system-sha256:` — наше добавление (engine_document.cpp:240),
   отсутствует в upstream.

## Задача

Перевести оба механизма на CRC-32, согласуясь с логикой beta 12.

### 1. layoutFontChecksum() — SHA-256 → CRC-32+size

**Текущий код** (beta.11, `engine_document.cpp` `layoutFontDigest()`):
```cpp
for (const auto &path : files) {
    auto digest = activeFonts.verifiedFontDigests.value(path);
    if (digest.isEmpty()) {
        QFile file(path);
        QCryptographicHash hash(QCryptographicHash::Sha256);
        if (file.open(QIODevice::ReadOnly) && hash.addData(&file))
            digest = hash.result().toHex();
    }
    catalog.addData(digest + '\n');
}
```

**Целевой код** (как в develop 90fabd0d):
```cpp
static QByteArray layoutFontChecksum(const QString &path)
{
    QFile file(path);
    if (!file.open(QIODevice::ReadOnly))
        return {};
    QByteArray buffer(64 * 1024, Qt::Uninitialized);
    uLong crc = crc32(0L, Z_NULL, 0);
    qint64 size = 0;
    for (;;) {
        const auto count = file.read(buffer.data(), buffer.size());
        if (count < 0) return {};
        if (!count) return QByteArray::number(size) + ':' + QByteArray::number(quint32(crc), 16);
        crc = crc32(crc, reinterpret_cast<const Bytef *>(buffer.constData()), uInt(count));
        size += count;
    }
}
```

**Что затронет:**
- `layoutFontDigest()` — каталог-хеш для кэша страниц (`estimateKey()`)
- Bundled шрифты сохраняют SHA-256 из `verifiedFontDigests` (манифест)
- Non-bundled/системные шрифты переходят на CRC-32+size
- Кэш страниц (`documentCacheName`) инвалидируется — старые кэши несовместимы

### 2. kobalt-system-sha256: → CRC-32+size

**Текущий код** (engine_document.cpp:228-242):
```cpp
for (const auto &path : font.files) {
    if (!fonts_.sources.systemFiles.contains(path))
        continue;
    QFile file(path);
    QCryptographicHash hash(QCryptographicHash::Sha256);
    if (!file.open(QIODevice::ReadOnly) || !hash.addData(&file)) { ... }
    const auto identity = QByteArray("kobalt-system-sha256:") + hash.result().toHex();
    fontMan->SetFontFileIdentity(..., identity);
}
```

**Целевой код:**
```cpp
const auto identity = QByteArray("kobalt-system-crc:") + layoutFontChecksum(path);
```

**Что затронет:**
- `SetFontFileIdentity` для firmware шрифтов
- Имя identity меняется с `kobalt-system-sha256:` на `kobalt-system-crc:`
- CREngine кэш шрифтов инвалидируется (identity изменился)

## Порядок выполнения

1. Реализовать `layoutFontChecksum()` как в develop
2. Использовать его в `layoutFontDigest()` для non-bundled шрифтов
3. Заменить `kobalt-system-sha256:` на `kobalt-system-crc:` + `layoutFontChecksum()`
4. Обновить тесты, проверяющие identity шрифтов
5. Документировать инвалидацию кэшей (pages + font cache)

## Риски

- CRC-32 не криптостойкий — но для кэш-ключей это достаточно (как в upstream)
- `layoutFontChecksum` возвращает `"size:crc"` — другой формат, чем SHA-256 hex
- Каталог `layoutFontDigest()` смешивает SHA-256 (bundled) и CRC-32+size (non-bundled)
  — это нормально, каталог хеширует их вместе через SHA-256
