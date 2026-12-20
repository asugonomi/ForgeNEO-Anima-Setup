function inputAccordionChecked(id, checked) {
    let accordion = gradioApp().getElementById(id);
    // Propagate a Gradio change (e.g. PNG Info) only toward the visible control.
    if (accordion?.visibleCheckbox) accordion.visibleCheckbox.checked = checked;
}

function setupAccordion(accordion) {
    let labelWrap = accordion.querySelector(".label-wrap");
    let gradioCheckbox = gradioApp().querySelector("#" + accordion.id + "-checkbox input");
    let extra = gradioApp().querySelector("#" + accordion.id + "-extra");
    let span = labelWrap.querySelector("span");
    const arrow = labelWrap.querySelector(":scope > .icon");

    let isOpen = function () {
        return labelWrap.classList.contains("open");
    };

    const syncOpenClass = () => accordion.classList.toggle("input-accordion-open", isOpen());
    syncOpenClass();
    let observerAccordionOpen = new MutationObserver(syncOpenClass);
    observerAccordionOpen.observe(labelWrap, {
        attributes: true,
        attributeFilter: ["class"],
    });

    if (extra) {
        labelWrap.insertBefore(extra, labelWrap.lastElementChild);
    }

    let visibleCheckbox = document.createElement("INPUT");
    visibleCheckbox.type = "checkbox";
    visibleCheckbox.checked = gradioCheckbox.checked;
    visibleCheckbox.id = accordion.id + "-visible-checkbox";
    visibleCheckbox.className = gradioCheckbox.className + " input-accordion-checkbox";
    span.insertBefore(visibleCheckbox, span.firstChild);

    accordion.visibleCheckbox = visibleCheckbox;
    accordion.onVisibleCheckboxChange = function () {
        if (gradioCheckbox.checked === visibleCheckbox.checked) return;
        gradioCheckbox.checked = visibleCheckbox.checked;
        updateInput(gradioCheckbox);
    };
    accordion.onChecked = function (checked) {
        visibleCheckbox.checked = checked;
        accordion.onVisibleCheckboxChange();
    };

    visibleCheckbox.addEventListener("click", function (event) {
        event.stopPropagation();
    });
    visibleCheckbox.addEventListener("keydown", event => event.stopPropagation());
    visibleCheckbox.addEventListener("input", accordion.onVisibleCheckboxChange);
    if (arrow) {
        // Keep keyboard activation of the header and the existing programmatic API.
        // A pointer on the title or free space must not expand the panel.
        labelWrap.addEventListener("click", event => {
            if (!event.detail || arrow.contains(event.target) || event.target === visibleCheckbox) return;
            if (extra?.contains(event.target)) return;
            event.stopImmediatePropagation();
        }, true);
        extra?.addEventListener("click", event => event.stopPropagation());
        labelWrap.style.cursor = "default";
        arrow.style.cursor = "pointer";
        visibleCheckbox.style.cursor = "pointer";
    }
}

onUiLoaded(function () {
    for (let accordion of gradioApp().querySelectorAll(".input-accordion")) {
        setupAccordion(accordion);
    }
});
