import { app } from "../../../scripts/app.js";
import { ComfyWidgets } from "../../../scripts/widgets.js";

console.log("[PromptLengthCalculator2] JS loaded");

app.registerExtension({
    name: "Custom.PromptLengthCalculator2",
    async beforeRegisterNodeDef(nodeType, nodeData, app) {
        if (nodeData.name === "PromptLengthCalculator2") {
            
            console.log('Custom.PromptLengthCalculator2: beforeRegisterNodeDef');

            // Перехватываем событие создания узла
            const onNodeCreated = nodeType.prototype.onNodeCreated;
            nodeType.prototype.onNodeCreated = function () {
                const r = onNodeCreated ? onNodeCreated.apply(this, arguments) : undefined;

                // Создаем текстовый виджет, который будет отображать нашу статистику
                // Мы делаем его readonly, чтобы пользователь не мог его редактировать руками
                const statsWidget = ComfyWidgets["STRING"](
                    this, 
                    "status", 
                    ["STRING", { multiline: true }], 
                    app
                ).widget;
                
                statsWidget.inputEl.readOnly = true;
                statsWidget.inputEl.style.opacity = "0.7";
                statsWidget.inputEl.style.fontSize = "11px";
                statsWidget.inputEl.style.fontFamily = "monospace";
                statsWidget.value = "chars: 0 | words: 0 | tokens: 0";

                // Сохраняем ссылку на виджет в самом объекте узла
                this.stats_widget = statsWidget;
                
                // Корректируем размер узла, чтобы новый виджет поместился
                this.setSize([300, 150]);
                return r;
            };

            // Перехватываем выполнение узла на сервере, чтобы обновить UI
            const onExecuted = nodeType.prototype.onExecuted;
            nodeType.prototype.onExecuted = function (message) {
                onExecuted?.apply(this, arguments);

                // Если сервер прислал нам массив stats
                if (message?.stats && this.stats_widget) {
                    const [char_count, word_count, token_count, summary] = message.stats;
                    // Обновляем текст внутри виджета на плашке
                    this.stats_widget.value = summary;
                }
            };
        }
    }
});
