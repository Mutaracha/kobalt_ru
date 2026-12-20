# Сборка из внешнего upstream

Репозиторий хранит патчи и инструменты форка, а не рабочую копию исходников
базовой beta. Источник закреплён профилями в `upstream.lock.json` (schema2): каждый содержит repository, точный
commit, series и prepare. Commit должен совпадать с upstream выбранной series.
Актуальный профиль — **beta12** (`platforms/beta12/series.json`, upstream
`288a2bdb…`). Профили beta11 и beta10 остаются полными воспроизводимыми
историческими комплектами; скрипт по умолчанию берёт beta11 из lock, поэтому
для текущей серии всегда указывайте `--version beta12`.

## Получение исходников

Из корня checkout (Python 3.9+ и Git):

```sh
python3 scripts/prepare_source.py --version beta12   # текущая серия
# без сети, если commit уже получен:
python3 scripts/prepare_source.py --offline --version beta12 --output build/source-offline
```

Выход по умолчанию — игнорируемый `build/source-beta12/` (имя следует за
профилем: `build/source-beta<версия>`). Существующий каталог не
перезаписывается. Скрипт получает конкретный commit, экспортирует его без смены
ветки и применяет выбранную серию проверенных по SHA-256 патчей. `external/` не копируется.
Полные upstream LICENSE, build scripts, dependencies и tests находятся в экспорте.
Далее используйте инструкции и presets внутри полученного дерева; например,
`cd build/source-beta12/platforms/desktop` для desktop. Qt5 собирается штатным
beta12 CI (`beta12-build.yml`) в SDK-контейнере, а не из корневого `platforms/kobo`.

## Где вносить изменения

Редактирование `build/source` само по себе не сохраняет изменения форка.
Нужно перенести diff относительно закреплённой базы в соответствующий patch,
обновить SHA-256 в series и заново экспортировать дерево. Каноническая серия
beta12 — в `platforms/beta12/patches/`; beta11 остаётся в `platforms/beta11/patches/`
как предыдущая серия, перемещение каталогов не требуется.
`platforms/control-beta10` и `platforms/patch-series` сохранены как исторические
воспроизводимые контрольные серии, а не активный источник.

При обновлении upstream меняйте lock и series вместе, разрешайте конфликты
явно и повторяйте Linux/Qt5, compatibility и updater-safety gates. Не заменяйте
commit на main/latest. Аудит миграции дополнительно получает исторические objects
beta10 и accepted fork; удаление рабочего дерева не удаляет историю.

## CI и поставка

Активная сборка: `.github/workflows/beta12-build.yml` (серия beta12);
audit-gate — `beta12.yml`, desktop-тесты — `beta12-desktop.yml`. Прежний
root-tree release workflow удалён: он не должен случайно собрать устаревшее дерево. Старые инструкции из
исторических документов и корневого README не являются командами этой схемы.
Provenance остаётся только во внешнем архиве сборки, не в установщике. Состав и
пути полного и малого пакетов не меняются.

Новые материалы пользователя: [`external/`](../external/README.md). Их включение
в продукт всегда явное. Удаление базового дерева не переписывает Git-историю и
не удаляет исторические версии; объём полного clone не обязан уменьшиться.


## Новые версии

Добавьте полный комплект патчей и manifest с `upstream`, exporter с интерфейсом
`prepare(root, output)` и запись в `versions` lock-файла. Идентификатор профиля
передаётся через `--version`; неизвестная версия, плавающий pin и расхождение
commit/series отклоняются. Существующие профили не переназначайте на другую beta.
Отдельный исторический RU-only overlay `platforms/control-beta10` не подменяет
полную beta10 series и не представлен как самостоятельная версия продукта.

Это фиксация базовой версии исходников, а не «последней сборки»: версию конкретных
патчей определяют commit нашего репозитория и хеши patch-файлов в series.
Provenance каждой сборки уже записывает upstream, исходный commit и patch hashes.

Папка `test & diagnostic/` удалена: вход FB2-034 с checksum находится в
`external/examples/fb2-034/`, исторические статус/каталог/WIP diff — в
`external/reports/legacy-diagnostics/`. Старые пути в исторических отчётах и
каталоге не переписываются как будто это актуальные материалы.
