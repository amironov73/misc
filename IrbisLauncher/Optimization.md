Сжать итоговый EXE для WinForms в NativeAOT можно, добавив в .csproj флаги оптимизации размера и отключения лишних подсистем BCL. 19 МБ — типичный базовый размер для WinForms с AOT, потому что `System.Windows.Forms` и `System.Drawing` тянут за собой много типов и метаданных.

**Безопасные настройки для .csproj**

Эти параметры почти не влияют на поведение обычного настольного приложения, но заметно урезают машинный код и служебные таблицы:

```xml
<PropertyGroup>
<OptimizationPreference>Size</OptimizationPreference>
<IlcFoldIdenticalMethodBodies>true</IlcFoldIdenticalMethodBodies>
<StackTraceSupport>false</StackTraceSupport>
<EventSourceSupport>false</EventSourceSupport>
<HttpActivityPropagationSupport>false</HttpActivityPropagationSupport>
<MetadataUpdaterSupport>false</MetadataUpdaterSupport>
<UseSystemResourceKeys>true</UseSystemResourceKeys>
</PropertyGroup>
```

* `OptimizationPreference (Size)`. Переключает компилятор со смешанного режима (баланс скорости и размера) на приоритет компактного кода. Для UI-приложения потеря пиковой пропускной способности обычно незаметна.

* `IlcFoldIdenticalMethodBodies (true)`. Объединяет тела методов с одинаковым сгенерированным кодом (особенно полезно для обобщений и шаблонных обработчиков событий).

* `StackTraceSupport (false)`. Убирает таблицы для генерации читаемых стектрейсов (в старых примерах вместо него встречается IlcGenerateStackTraceData). Если в логах нужны имена методов и номера строк при падениях, этот флаг лучше оставить по умолчанию.

* `UseSystemResourceKeys (true)`. Заменяет полные тексты стандартных исключений BCL на короткие ключи ресурсов.

* `EventSourceSupport`, `HttpActivityPropagationSupport`, `MetadataUpdaterSupport (false)`. Отключают трассировку EventSource, распределённую диагностику HTTP и инфраструктуру Hot Reload, которые не нужны в готовом EXE.

**Что даёт ещё больший эффект, но требует проверки**

* Отключение глобализации (`<InvariantGlobalization>true</InvariantGlobalization>`). Убирает таблицы культур и сортировки ICU. Для русскоязычного интерфейса с кириллицей включать его стоит осторожно: сортировка строк, сравнение без учёта регистра и форматирование дат/чисел перейдут на инвариантную культуру.

* Сжатие самого EXE. Если нужен минимальный размер файла именно на диске или при передаче, готовый NativeAOT-бинарник хорошо жмётся упаковщиками вроде UPX — правда, часть антивирусов (включая Microsoft Defender) иногда реагирует на упакованные EXE ложными срабатываниями.

* Чего для WinForms включать не стоит. Флаг `<IlcDisableReflection>true</IlcDisableReflection>` даёт самую крупную экономию на консольных утилитах, но WinForms активно опирается на рефлексию (привязка данных, PropertyGrid, сериализация ресурсов .resx, часть контролов), поэтому приложение с ним почти наверняка сломается в рантайме.

* Размер иконки. Если иконка содержит несжатые кадры 256×256 в формате BMP вместо PNG, это само по себе способно добавить несколько сотен килобайт прямо в ресурсы EXE.
