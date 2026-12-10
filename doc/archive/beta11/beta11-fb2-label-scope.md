# Нижний индекс FB2: ограничение области и проверка версий

## Принятое уточнение

По указанию пользователя: нормализовать только индекс нижней сноски FB2 —
уменьшенное надстрочное число без скобок, точек, подчёркиваний и оформления
источника. К тексту примечания дополнительных преобразований не применять.
EPUB сохраняет сноски upstream. Не повышать версии кэша ради этой задачи.

## Реализация

В слое beta11 030 CSS индексов подключён только при fb2Document_. Размер
`0.6rem` восстанавливает прежний ориентир `0.75 × 0.8rem`; точный вид на устройстве
ещё не принят. Номер выносится в отдельный span вне исходного оформления,
а из исходных текстовых узлов удаляется только числовой префикс с его скобками
и пунктуацией. Исходные элементы/IDs/вложенное оформление оставляются на месте;
не добавляется и не нормализуется пробел после номера, текст не flatten-ится.
Новая разметка идемпотентна. Ранее удалённые старой сборкой детали оформления
невозможно восстановить из одного уже преобразованного DOM; это не обещание
восстановить утраченные атрибуты внутри старого кэша.

`markPageNotes` для EPUB восстановлен из pinned upstream 9f74370f, кроме раннего
перехода в отдельный FB2 `markFb2PageNotes`. Точное совпадение оставшегося тела
функции проверяет Python guard. Gutenberg a.label больше не получает FB2 marker;
правила a.label/_idFootnoteAnchor ради FB2 не добавляются. Это исправление области
сносок, не откат остальных ранее согласованных возможностей EPUB всего форка.

## Версии: найденное расхождение

В 857d9eb реально оставалось `rendering_version=28`, upstream beta11 имеет 27.
Прежний отчёт 075 ошибочно называл 28 значением базы. В промежуточном 421f9c0
также были rendering_version=29, kobalt.page-notes.version=2 и
kobalt.note-labels.version=4. К 857d9eb последние две дельты уже убраны, но 28
осталось. Сейчас весь platforms/cache-policy.cmake снова побайтово upstream:
27, исходный layout_policy; новых номеров не введено. Нового note-labels.version
нет, upstream page-notes marker остаётся 1. FB2 алгоритм читает >=1 как done,
EPUB — исходное upstream ==1.

Уже существовавший форковый токен `:fb2-v10:` в ключе parsed cache оставлен без
изменения; это отдельная ранее введённая дельта к `:fb2-v9:` из a5fe3e5, а не
upstream schema/version. Нового v11 не введено. Профиль, книги, позиции, закладки
и настройки не удаляются; команды очистки кэша не добавлены. Откат 28 → 27 может
вызвать штатное перестроение layout, поскольку rendering policy вновь другая;
это не миграция пользовательских данных и не требование ручной очистки.

## Проверки

Добавлены guards: точное тело EPUB marking, FB2-only CSS, точная upstream cache
policy без повышения версий. Native FB2 fixture расширена: скобки/точки,
вложенная emphasis с ID и текстом в том же run; проверяются ID/элемент/текст и
кегль 55–65% корневого вместо слабого «меньше root». Добавлен EPUB fixture:
Gutenberg a.label сохраняет `[10].`, ни один EPUB узел не получает FB2 label.
Сохранён native cache-reopen/idempotence test.

Локальные Python guards не являются выполнением C++/растровых тестов.
Native, Qt5/package и проверка устройства фиксируются отдельно после CI.

Локально: полный экспорт8 слоёв PASS; Python19 beta11 +15 patch-series +4
source-layout PASS; diff-check вне patch PASS. CMake source-checks **FAIL**:
унаследованные `home sleep cover fallback` и include `reading/locale_font_roles.h`
не внесены в allowlist. Эти места текущая дельта не меняла; allowlist не расширялся
без разрешения. Это отдельный незакрытый результат, не общий PASS проверок.
На импортированной базе bce11cc0 CI beta11 и ordered-series завершились success,
но Russian overlay checks завершились failure; новый runtime этими прогонами
не проверен.


## CI текущего runtime

Runtime `046b3aac1eab8acd005a050ee7f42d6d16ff4da1`, сборка **100073**.
[Beta11 CI47337766672](https://github.com/Mutaracha/kobalt_ru/actions/runs/47337766672)
завершён SUCCESS: audit18s, updater safety1m38s, Qt5/package4m54s,
Linux выбранные native regressions7m16s. Выполнен fb2-engine с новыми label/EPUB
fixtures и прежним cache test, selected lifecycle/engine-activity/standby-input,
locale/presentation и прочие scoped наборы workflow. Это не полный native suite
и не аппаратная приёмка.

[Полный Qt5 пакет](https://github.com/Mutaracha/kobalt_ru/actions/runs/47337766672/artifacts/15843745292),
`Kobalt-ru-beta11-candidate-qt5-UNVERIFIED`, 48438633 bytes. Это artifact с полным
installer ZIP, SHA256SUMS/provenance/INSTALL-RU, не audit artifact. Отдельный
reader library artifact15843690437 не является самостоятельным установщиком.
Резервная копия профиля перед установкой обязательна. Для физической проверки:
FB2 номер/пунктуация/малый надстрочный кегль и неизменный текст; EPUB прежний вид;
повторное открытие книги; длительный Hybrid count с диагностикой. Сон остаётся
открытым дефектом — успешный gate regression не заменяет его исправление.

Отдельный локальный source-check FAIL, описанный выше, CI success не отменяет.
Документирующий следующий commit не является новым runtime/пакетом.
