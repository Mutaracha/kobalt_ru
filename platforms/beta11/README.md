# Beta11: отдельный переход, без замены beta10

**Текущий статус: аудит, не готовая сборка.** Workflow `Beta11 migration (audit only)`
не создаёт установщик. Успех этого workflow означает воспроизводимость анализа,
а не успешный порт, компиляцию или приёмку beta11.

## Зафиксированные источники

- Принятый стек beta10 с последним изменением батареи:
  `65d656cb5058d3af2a905b99823e84083392e92e` (CI46284510477 PASS;
  device acceptance отражённой батареи отдельно не подтверждена).
- Upstream beta10: `1796a32559dbb2912bd565990d1c7a0ca7ac4e52`.
- **Релизный** upstream beta11: `9f74370fb41571bc3a338cf979699077067d9c0d`,
  тег `v1.0-beta.11`. Не использовать предварительный beta11 commit88c417a3
  вместо финального тега.
- Релиз: https://github.com/nicoverbruggen/kobalt/releases/tag/v1.0-beta.11 .

`migration.json` — единственные входные pins аудита. Ветку не переключаем.
`platforms/patch-series` и `.github/workflows/patch-series.yml` остаются beta10.
Не менять их upstream SHA на beta11: это не переносит содержимое патчей.

## Воспроизведение

```sh
git fetch --no-tags https://github.com/nicoverbruggen/kobalt.git 1796a32559dbb2912bd565990d1c7a0ca7ac4e52 9f74370fb41571bc3a338cf979699077067d9c0d
git fetch --no-tags origin 65d656cb5058d3af2a905b99823e84083392e92e
python3 -m unittest discover -s platforms/beta11 -p 'test_*.py' -v
python3 platforms/beta11/audit.py --output build/beta11-audit
```

Output должен быть новым каталогом. Скрипт восстанавливает весь стек из pinned
коммита, проверяет SHA256 каждого из семи патчей и выполняет per-file diff3
относительно точной базы. Грязное корневое дерево не используется как runtime.
Ничего не коммитит, не переключает ветку, не меняет исходники и не выпускает пакет.
`initial-audit.json` фиксирует исходный результат; CI воспроизводит его.
Конфликтные diff3 доступны только в артефакте CI, не засоряют Git.

## Результат

675 upstream файлов изменено между beta10 и beta11. Из 183 путей, изменённых
форком относительно beta10:

- 88 `fork-only`: upstream не менял соответствующее содержимое;
- 68 `text-merge-needs-review`: diff3 не конфликтует, семантика ещё не проверена;
- 27 `conflict-text`: ручное разрешение необходимо.

**Ни одна из этих категорий не равна успешной сборке или проверке поведения.**
Полный список в `initial-audit.json`. Не переносить старую реализацию целого
файла поверх beta11 ради удаления маркеров конфликтов.

## Последующие обязательные этапы

1. Разрешить конфликты в build/provenance, ресурсах/шрифтах, UI, затем engine/session.
   Сохранить новые upstream APIs и исправления, минимально перенести fork delta.
2. Проверить 68 автоматических объединений, особенно Hybrid, отмену задач,
   сохранение, сон/выключение и font identity. Не дублировать уже вошедшие fixes.
3. Обновить RU: beta11 добавляет 104 English keys и удаляет 7 относительно
   исходной beta10 (не полный locale acceptance). Сохранить согласованные переводы,
   добавить новые строки и проверку placeholders/coverage.
4. Сохранить FB2/comics, пользовательские настройки/профиль, typography, статус
   меню, обложки вне ридера, суженные вкладки и отражённую батарею.
5. **До выпуска заблокировать upstream self-update для форка** либо реализовать
   проверяемый отдельный fork release channel. `platforms/kobo/update/download.cpp`
   beta11 по умолчанию использует `nicoverbruggen/kobalt`; смены fork name недостаточно.
   Нельзя позволить автоматическому обновлению затереть kobalt_ru штатным пакетом.
6. Создать отдельную beta11 patch series/reference (не менять принятую beta10),
   собирать из pristine beta11, запускать native и Qt5/package gates. Включить
   реальные FB2 Layout и sleep/private/lifecycle regressions, не cache probe.
7. Подготовить проверяемый installer с fork provenance; резервное копирование
   `.adds/kobalt` перед установкой. По upstream release notes beta11 сбрасывает
   старые parsed-book caches при миграции; это не удаление позиций/закладок.
   Не превращать ожидаемое первое перестроение кэша в возобновление старого дефекта.
8. Device acceptance FB2/EPUB/Hybrid, сохранённая середина, RU/EN, сон/off, USB,
   настройки и новые beta11 функции. Лишь затем объявлять обновление завершённым.
