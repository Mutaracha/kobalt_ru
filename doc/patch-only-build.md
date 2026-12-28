# Сборка из внешнего upstream

Репозиторий хранит патчи и инструменты форка, а не рабочую копию исходников
базовой версии. Источник закреплён профилями в `upstream.lock.json` (schema2):
каждый содержит repository, точный commit, series и prepare. Commit должен
совпадать с upstream выбранной series.

**Текущий профиль для разработки — RC1** (`platforms/rc1/series.json`, upstream
`8fe1ec9f22a6c43fc76c897f30f24f827e156d05`). Beta 12
(`platforms/beta12/series.json`, upstream `288a2bdb…`) сохранён как исторический
и device-базовый профиль; `build/source-beta12/` нельзя использовать как текущую
кодовую базу или источник поведения EPUB. Профили beta11 и beta10 остаются
воспроизводимыми историческими комплектами. Скрипт по умолчанию берёт beta11 из
lock, поэтому для текущей работы всегда указывайте `--version rc1` явно.

## Получение исходников

Из корня checkout (Python 3.9+ и Git):

```sh
python3 scripts/prepare_source.py --version rc1   # текущий RC1 профиль
# без сети, если pinned commit уже получен:
python3 scripts/prepare_source.py --offline --version rc1 \
  --output build/source-rc1-offline
```

Выход по умолчанию — игнорируемый `build/source-rc1/`; имя следует за профилем.
Существующий каталог не перезаписывается, поэтому при повторном экспорте выберите
новый ignored путь. Скрипт получает конкретный commit, экспортирует его без смены
ветки и применяет только prepared/ready слои RC1 в заданном порядке. Пока в
`series.json` есть planned-слои, это partial export, а не кандидат; policy и
список применённых слоёв записаны в `series-provenance.json`. `external/` не
копируется. Полные upstream LICENSE, build scripts, dependencies и tests
находятся в экспорте.

Для проверки именно текущего профиля используется отдельный скрипт:

```sh
python3 platforms/rc1/verify_series.py \
  --report build/rc1-series-report.json
```

Он проверяет lock, `platforms/rc1/series.json`, ordered prefix, SHA-256 и реальное
`git apply --check` prepared-слоёв к pinned RC1. Скрипт не делает сетевых запросов;
upstream object должен быть локально. Успешный результат не означает сборку,
package validation или device acceptance.

`platforms/rc1/audit.py` — исторический migration probe: он проверяет старые патчи
`platforms/beta12/series.json` против pristine RC1. Его отчёт нельзя использовать
как вердикт текущей RC1-серии. Сборка RC1 использует собственные RC1 `cmake`
presets и инструкции `doc/building.md`; старая команда beta 12
`platforms/kobo/build.sh` в RC1-экспорте отсутствует. Qt5 собирается в SDK-контейнере
CI (`.github/workflows/rc1-build.yml`), а не из исторического root-tree пути.

## Где вносить изменения

Редактирование `build/source-rc1` само по себе не сохраняет изменения форка.
Нужно перенести diff относительно закреплённой RC1-базы в соответствующий RC1
patch, обновить SHA-256 в `platforms/rc1/series.json` и заново экспортировать
дерево. Каноническая серия RC1 — в `platforms/rc1/patches/`; каждый новый patch
применяется к «RC1 + все предыдущие RC1-слои». Beta 12 можно использовать только
как исторический источник для миграционного сравнения, не как текущий код.
`platforms/control-beta10` и `platforms/patch-series` сохранены как исторические
воспроизводимые контрольные серии, а не активный RC1 источник.

При обновлении upstream меняйте lock и series вместе, разрешайте конфликты явно
и повторяйте Linux/Qt5, compatibility и updater-safety gates. Не заменяйте commit
на main/latest. Аудит миграции дополнительно получает исторические objects beta10
и accepted fork; удаление рабочего дерева не удаляет историю.

## CI и поставка

Активные RC1-линии:

- `.github/workflows/rc1.yml` — тесты Python-инструментов,
  `verify_series.py` для текущего RC1-series и экспорт prepared-префикса;
- `.github/workflows/rc1-desktop.yml` — Linux desktop compile и выбранные RC1
  fork-тесты;
- `.github/workflows/rc1-build.yml` — Kobo Qt5 SDK build, package validation и
  артефакты полного installer и reader-library overlay.

Beta 12 workflows остаются историческими/device-базовыми линиями, пока RC1 не
пройдет собственную приёмку; их зелёный результат не доказывает RC1. Provenance
остается только во внешнем архиве сборки, не в установщике. Состав и пути полного
и малого пакетов не меняются без отдельного решения.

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
