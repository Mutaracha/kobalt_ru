# Полный перенос kobalt_ru на beta11 — кандидат для устройства

## Источники и границы

Upstream: релиз v1.0-beta.11,9f74370fb41571bc3a338cf979699077067d9c0d.
Fork baseline:65d656cb5058d3af2a905b99823e84083392e92e, включая отражённую батарею.
Beta10 series/workflow сохранены. Новая серия находится в platforms/beta11/series.json;
экспорт полный, все семь prepared-патчей применяются вместе. Prepared здесь
означает кандидата с обязательной проверкой CI, не device acceptance.

## Разрешение расхождений

- Сохранены новые upstream API, normalizing light weights, расширенные варианты
  меню, slot options, обновлённый refresh API, функции KOSync и пакетный загрузчик.
- FB2/comics и принятые fork guards перенесены в новую базу. Изменения numeric
  element IDs в beautifier/alignment объединены с FB2 semantic exclusions.
- Извлечённый fork PageDrawBuffer сохранён; изменения beta11 IllustrationProbe
  перенесены в общий header, используемый также comics.
- Content-addressed font directory beta11 сохранена вместе с ограниченной
  firmware-byte identity форка и соответствующим regression.
- Новый build number и release version входят в exported source-info.json.
  Fork provenance помещается рядом с профилем, не подменяет upstream manifest
  пакета. Bootstrap, reader payload и каждый payload checksum проверяются отдельно.
- Переименования upstream objectName согласованы с fork callbacks/tests;
  новые beta11 имена остаются основными, fork-only controls сохранены.
- Сохранены RU locale font roles, Shantell Sans/Noto UI, KF Sable и другие
  согласованные assets. Новые upstream шрифты не удаляются. Локальные supplied
  fonts не ищутся в upstream ebook-fonts archive.
- Перенесены comics preview/current-frame fallback, Hybrid zero-fraction guards,
  save-position/cache policies, toolbar dark/comics, menu status, privacy,
  обложка Home sleep/off, узкие вкладки и отражённая батарея.
- Добавлены переводы 104 новых ключей beta11. Сохранены прежние согласованные
  переводы; удалённые upstream keys не удерживаются без использования.
  Toolbar dark-mode теперь использует текущий settings.dark_mode.

## Запрет upstream OTA

Пользователь разрешил скрыть отдельную кнопку либо отключить функцию при наличии
автоматики. В beta11 обнаружена ежедневная auto-check при открытии по Wi-Fi.
Production updater отключён на уровне библиотеки: hasUpdateApi=false,
Download check/fetch/get и transaction Check/Update запрещены. Prepare/Start/
Recover/Accept/FinishMigration и обычная синхронизация/KOSync сохранены.
Встроенная проверка не сможет заменить форк штатным Kobalt. Fixture library
остаётся доступной только для upstream recovery/manifest regression tests.

## Проверки

Локально: 12 migration/collector unit tests PASS; полный экспорт семи патчей
применим. 1641 runtime source files совпадают побайтово с разрешённым деревом
(служебные source-info/provenance добавляются exporter-ом отдельно).
Начальный аудит воспроизводим:183 fork paths,27 исходных конфликтных файлов;
это исторический baseline, а не список текущих неразрешённых маркеров.

CI46307423661 PASS для build commit1dd1b561: полный Linux и Qt5 compile/tests,
аудит, updater safety и installer validation.
[Пакет Qt5](https://github.com/Mutaracha/kobalt_ru/actions/runs/46307423661/artifacts/15329035857)
(artifact15329035857,48829132 bytes). Пользователь подтвердил установку, работу основных функций и сохранность
позиции в книге. Базовая проверка устройства пройдена; это не подтверждение
каждого пункта расширенного checklist ниже.
Прямая загрузка артефакта в sandbox запрещена сетевым доступом к Azure blob;
пользователь скачивает через GitHub Actions. Пакет не дублируется в Git.
Ранние configure failures (отсутствие exported version и удалённый string key)
не являются проверенными пакетами и для устройства не предлагаются.

## Установка кандидата и проверка

Использовать только проверенный полный Qt5 ZIP, не отдельную .so. Закрыть Kobalt,
сохранить резервную копию всей .adds/kobalt. Скопировать .adds и .kobo из ZIP
в корень устройства с объединением папок, не удаляя старый профиль. Не распаковывать
KoboRoot.tgz. Beta11 использует releases/current/package и отдельный bootstrap.
Первое открытие перестроит старый parsed-book cache согласно upstream миграции;
позиции, закладки, аннотации, статистика и настройки должны сохраниться.

Device gate: FB2/EPUB с сохранённой середины, новая FB2 Hybrid, Layout/comics
round-trip, RU/EN, шрифты и новые slot/menu settings beta11, сон/off внутри/вне
ридера, private book, USB и повторный запуск. Проверить отсутствие Manage updates
и auto-check; синхронизация должна продолжать работать. Временный cache probe
не возвращается; общий вопрос старого cache-дефекта остаётся закрытым.
