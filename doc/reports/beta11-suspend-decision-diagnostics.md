> Уточнение аудита: `gate_asked=false` не доказывает отсутствие более раннего
> вызова гейта: счётчик снимается внутри power-write hook. Снимок engine state
> также сделан после boolean-проверки. Утверждение ниже о полном отсутствии
> поведенческой дельты требует проверки callback при nickel=false.
> См. [аудит](beta11-post-a5fe3e5-audit.md). Это диагностика, не исправление сна.

# Диагностика решений о сне (036)

Цель: по следующему журналу отличить три разных случая, которые сейчас
выглядят одинаково:

1. Nickel вообще не спросил наш гейт и уснул сам;
2. Nickel спросил, его собственный `canSuspend` ответил `false`;
3. гейт ответил `true` при активной работе движка — то есть ошибка наша.

Поведение не меняется: добавлены только события.

## Что теперь пишется

- **`can-suspend`** — на каждый ответ `NativeLifecycle::canSuspend()`, вместе с
  причиной: `engine-busy`, `sleep-save`, `sleep-view-check`, `usb`,
  `powering-off`, `opening`, `draining`, `opening-drain`, `reader-pending`,
  `idle`, `no-lifecycle`. Поля: `allowed`, `reason`, `engine_active`,
  `engine_parked`, `drains`, `engine_paused`, а также `asleep`, `draining`,
  `usb_pending`, `saving_before_sleep`.
- **`can-suspend-answer`** — на каждый вызов перехватчика: `nickel` (ответ самого
  Nickel) и `kobalt` (наш гейт). Разделяет случаи 2 и 3.
- **`kernel-suspend-result`** — добавлены `gate_asked` и `gate_answers`. Если с
  момента входа в попытку счётчик не изменился, запись в `/sys/power/state`
  прошла без вопроса к гейту — это случай 1.

Счётчик ответов живёт в `standby_input`, поэтому `native_lifecycle` и
`standby_input` не приобрели взаимной зависимости, а тесты `standby_input` и
`touch_rotation`, которые компилируют один файл, по-прежнему собираются.

## Как читать следующий журнал

Взять длинный сон, пересекающийся с `Full document`, и посмотреть:

| наблюдение | вывод |
|---|---|
| есть `can-suspend-answer` перед сном, `kobalt=false` | Nickel уснул против нашего ответа |
| есть `can-suspend-answer`, `nickel=false` | отказ был на стороне Nickel |
| `can-suspend` с `reason=engine-busy` и `allowed=true` | ошибка учёта в гейте |
| `gate_asked=false` и нет `can-suspend` перед сном | Nickel не спрашивал |

## Тесты

- `platform.native-lifecycle`: `can-suspend` пишется с причиной `engine-busy`
  при активном job, с `idle` после его завершения, и наблюдаемость не меняет
  ответ гейта.
- Оба CI-профиля уже собирают и запускают этот набор (патч 035).

CI и устройство ещё не подтверждали это изменение.
