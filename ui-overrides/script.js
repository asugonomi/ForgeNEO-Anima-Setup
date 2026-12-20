function gradioApp() {
    const elems = document.getElementsByTagName("gradio-app");
    const elem = elems.length == 0 ? document : elems[0];

    if (elem !== document) {
        elem.getElementById = function (id) {
            return document.getElementById(id);
        };
    }
    return elem.shadowRoot ? elem.shadowRoot : elem;
}

/**
 * Get the currently selected top-level UI tab button (e.g. the button that says "Extras").
 */
function get_uiCurrentTab() {
    return gradioApp().querySelector("#tabs > .tab-nav > button.selected");
}

/**
 * Get the first currently visible top-level UI tab content (e.g. the div hosting the "txt2img" UI).
 */
function get_uiCurrentTabContent() {
    return gradioApp().querySelector('#tabs > .tabitem[id^=tab_]:not([style*="display: none"])');
}

const uiUpdateCallbacks = [];
const uiAfterUpdateCallbacks = [];
const uiLoadedCallbacks = [];
const uiTabChangeCallbacks = [];
const optionsChangedCallbacks = [];
const optionsAvailableCallbacks = [];
let uiCurrentTab = null;

/**
 * Register callback to be called at each UI update.
 * The callback receives an array of MutationRecords as an argument.
 */
function onUiUpdate(callback) {
    uiUpdateCallbacks.push(callback);
}

/**
 * Register callback to be called soon after UI updates.
 * The callback receives no arguments.
 *
 * This is preferred over `onUiUpdate` if you don't need
 * access to the MutationRecords, as your function will
 * not be called quite as often.
 */
function onAfterUiUpdate(callback) {
    uiAfterUpdateCallbacks.push(callback);
}

/**
 * Register callback to be called when the UI is loaded.
 * The callback receives no arguments.
 */
function onUiLoaded(callback) {
    uiLoadedCallbacks.push(callback);
}

/**
 * Register callback to be called when the UI tab is changed.
 * The callback receives no arguments.
 */
function onUiTabChange(callback) {
    uiTabChangeCallbacks.push(callback);
}

/**
 * Register callback to be called when the options are changed.
 * The callback receives no arguments.
 */
function onOptionsChanged(callback) {
    optionsChangedCallbacks.push(callback);
}

let opts = {};

/**
 * Register callback to be called when the options (in opts global variable) are available.
 * The callback receives no arguments.
 * If you register the callback after the options are available, it's just immediately called.
 */
function onOptionsAvailable(callback) {
    if (Object.keys(opts).length > 0) {
        callback();
        return;
    }

    optionsAvailableCallbacks.push(callback);
}

function executeCallbacks(queue, arg) {
    for (const callback of queue) {
        try {
            callback(arg);
        } catch (e) {
            console.error("error running callback", callback, ":", e);
        }
    }
}

let uiAfterUpdateTimeout = null;

/**
 * Schedule the execution of the callbacks registered with onAfterUiUpdate.
 * The callbacks are executed after a short while, unless another call to this function is made.
 * TL;DR: The callbacks are executed only once even when there are multiple mutations observed.
 */
function scheduleAfterUiUpdateCallbacks() {
    clearTimeout(uiAfterUpdateTimeout);
    uiAfterUpdateTimeout = setTimeout(function () {
        executeCallbacks(uiAfterUpdateCallbacks);
    }, 250);
}

let executedOnLoaded = false;

document.addEventListener("DOMContentLoaded", function () {
    const mutationObserver = new MutationObserver(function (m) {
        if (!executedOnLoaded && gradioApp().querySelector("#txt2img_prompt")) {
            executedOnLoaded = true;
            executeCallbacks(uiLoadedCallbacks);
        }

        executeCallbacks(uiUpdateCallbacks, m);
        scheduleAfterUiUpdateCallbacks();
        const newTab = get_uiCurrentTab();
        if (newTab && newTab !== uiCurrentTab) {
            uiCurrentTab = newTab;
            executeCallbacks(uiTabChangeCallbacks);
        }
    });
    mutationObserver.observe(gradioApp(), { childList: true, subtree: true });
});

// Keyboard Shortcuts:
// - Ctrl + Enter to start/restart a generation
// - Alt / Option + Enter to skip a generation
// - Esc to interrupt a generation

document.addEventListener("keydown", function (e) {
    const isEnter = e.key === "Enter";
    const isCtrlKey = e.metaKey || e.ctrlKey;
    const isAltKey = e.altKey;
    const isEsc = e.key === "Escape";

    if (!((isCtrlKey && isEnter) || (isAltKey && isEnter) || isEsc)) return;

    const tabContent = get_uiCurrentTabContent();
    const generateButton = tabContent.querySelector("button[id$=_generate]");
    const interruptButton = tabContent.querySelector("button[id$=_interrupt]");
    const skipButton = tabContent.querySelector("button[id$=_skip]");

    if (isCtrlKey && isEnter) {
        e.preventDefault();

        if (interruptButton.style.display === "block") {
            interruptButton.click();
            if (opts.ctrl_enter_interrupt) return;

            if (window._interruptObserver) window._interruptObserver.disconnect();
            window._interruptObserver = new MutationObserver((mutationList, observer) => {
                for (const mutation of mutationList) {
                    if (mutation.type === "attributes" && mutation.attributeName === "style") {
                        if (interruptButton.style.display === "none") {
                            generateButton.click();
                            observer.disconnect();
                            window._interruptObserver = null;
                            break;
                        }
                    }
                }
            });

            window._interruptObserver.observe(interruptButton, { attributes: true });
        } else {
            generateButton.click();
        }

        return;
    }

    if (isAltKey && isEnter) {
        e.preventDefault();
        skipButton.click();
        return;
    }

    if (isEsc) {
        const globalPopup = document.querySelector(".global-popup");
        const lightboxModal = document.querySelector("#lightboxModal");

        const isPopupActive = globalPopup && globalPopup.style.display !== "none";
        const isLightboxFocused = document.activeElement === lightboxModal;

        if (!isPopupActive && !isLightboxFocused && interruptButton.style.display === "block") {
            e.preventDefault();
            interruptButton.click();
        }
    }
});

/**
 * Check whether an UI element is not in another hidden element or tab content
 */
function uiElementIsVisible(el) {
    if (el === document) {
        return true;
    }

    const computedStyle = getComputedStyle(el);
    const isVisible = computedStyle.display !== "none";

    if (!isVisible) return false;
    return uiElementIsVisible(el.parentNode);
}

function uiElementInSight(el) {
    const clRect = el.getBoundingClientRect();
    const windowHeight = window.innerHeight;
    const isOnScreen = clRect.bottom > 0 && clRect.top < windowHeight;

    return isOnScreen;
}

// Gradio 4.40 re-renders the entire Blocks tree even for a local property
// already applied by its Svelte component, or an empty list of JS outputs.
// Handle known bindings, local effects and one state-only setter. Leave
// visible outputs, chained actions and multi-subscriber events with Blocks.
onUiLoaded(function bindLocalControlUpdates() {
    const config = window.gradio_config;
    if (config?.version !== "4.40.0") return;
    const app = gradioApp();
    const controls = new Map();
    const handlers = new Map();
    const stateSetters = new Map();
    // Only reuse the client that owns the mounted UI and its session.
    const client = app.app?.$$?.ctx?.find?.(v => v?.config?.components === config.components &&
        v.config.dependencies === config.dependencies && typeof v.submit === "function");
    const single = new Map();
    const chained = new Set(config.dependencies.map(d => d.trigger_after));
    for (const d of config.dependencies) {
        for (const [id, event] of d.targets) {
            const key = id + ":" + event;
            single.set(key, single.has(key) ? null : d);
        }
    }
    for (const c of config.components) {
        const id = c.props.elem_id || "";
        if (typeof id !== "string") continue;
        const tab = c.type === "tabs" && /^(tabs|(txt2img|img2img)_extra_tabs)$/.test(id);
        const section = c.type === "accordion" && app.getElementById(id)?.classList.contains("input-accordion");
        const check = c.type === "checkbox" && id.endsWith("-checkbox") &&
            app.getElementById(id.slice(0, -9))?.classList.contains("input-accordion");
        const dimension = c.type === "slider" && /^(txt2img|img2img)_(width|height)$/.test(id);
        const adTab = c.type === "checkbox" && /^script_(txt2img|img2img)_adetailer_ad_tab_enable(_\d+(st|nd|rd|th))?$/.test(id);
        const subtab = c.type === "tabitem" && /^(txt2img|img2img)_extra_tabs$/.test(c.parent?.props.elem_id);
        if (tab || section || check || dimension || adTab) {
            controls.set(c.id, {c, prop: tab ? "selected" : section ? "open" : "value"});
        }
        if (adTab && client) {
            const d = single.get(c.id + ":change");
            const state = config.components.find(s => s.id === d?.outputs[0]);
            if (d?.backend_fn && !d.js && d.queue === false && d.trigger_mode === "always_last" &&
                d.inputs.length === 2 && d.inputs[1] === c.id && d.outputs.length === 1 &&
                state?.type === "state" && state.id === d.inputs[0] &&
                !d.collects_event_data && !chained.has(d.id) &&
                !config.dependencies.some(x => x.targets.some(([id]) => id === state.id))) {
                stateSetters.set(c.id, {c, d, state, busy: false, changed: false});
            }
        }
        if (!(check || dimension || subtab)) continue;
        const key = c.id + (subtab ? ":select" : ":change");
        const d = single.get(key);
        if (!d || d.backend_fn || d.outputs.length || d.collects_event_data ||
            typeof d.frontend_fn !== "function" || typeof d.js !== "string" || chained.has(d.id)) continue;
        const syncCheck = check && d.inputs.length === 1 && d.inputs[0] === c.id && d.js.includes("inputAccordionChecked(");
        const localAction = !d.inputs.length && ((dimension && d.js.includes("ForgeCouple.preview(")) ||
            (subtab && d.js.includes("extraNetworks")));
        if (syncCheck || localAction) {
            handlers.set(key, {c, d});
        }
    }
    app.addEventListener("prop_change", e => {
        const item = controls.get(e.detail?.id);
        if (!item?.c.instance || window.gradio_config !== config) return;
        const {prop, value} = e.detail;
        if (item.prop !== prop && !(item.c.type === "slider" && prop === "value_is_output")) return;
        // Gradio gives anonymous tab items an object as an identity token.
        if (prop !== "selected" && !["string", "number", "boolean"].includes(typeof value)) return;
        item.c.props[prop] = value;
        e.stopPropagation();
    }, true);
    // ADetailer stores the tab flag in server-side gr.State. Submit the same
    // request, serializing rapid changes, without redrawing Blocks for null.
    async function saveTab(item, target, detail) {
        if (item.busy) {
            item.changed = true;
            return;
        }
        const {c, d} = item;
        item.busy = true;
        try {
            do {
                item.changed = false;
                let saved = false;
                for await (const msg of client.submit(d.id, [null, c.props.value], null, c.id)) {
                    if (msg.type === "data") saved = msg.data?.length === 1 && msg.data[0] === null;
                    if (msg.type === "status" && msg.stage === "error") throw new Error("ADetailer change failed");
                    // The 4.40 submission stream stays open after completion.
                    if (msg.type === "status" && msg.stage === "complete") break;
                }
                if (!saved) throw new Error("Unexpected ADetailer state response");
            } while (item.changed && config === window.gradio_config);
        } catch {
            // Restore normal Gradio submission and error reporting for this
            // idempotent setter. Replay only the current value, never stale ones.
            stateSetters.delete(c.id);
            console.warn("Returning ADetailer tab changes to Gradio");
            if (config === window.gradio_config && target.isConnected) {
                target.dispatchEvent(new CustomEvent("gradio", {detail, bubbles: true, composed: true}));
            }
        } finally {
            item.busy = false;
        }
    }
    app.addEventListener("gradio", e => {
        const setter = e.detail?.event === "change" ? stateSetters.get(e.detail.id) : null;
        if (setter?.c.instance && setter.state.props.value === null && window.gradio_config === config && typeof setter.c.props.value === "boolean") {
            e.stopPropagation();
            requestAnimationFrame(() => saveTab(setter, e.target, e.detail));
            return;
        }
        const item = handlers.get(e.detail?.id + ":" + e.detail?.event);
        if (!item?.c.instance || window.gradio_config !== config) return;
        const {c, d} = item;
        if (d.backend_fn || d.outputs.length) return;
        e.stopPropagation();
        requestAnimationFrame(() => d.frontend_fn(d.inputs.length ? [c.props.value] : []));
    }, true);
});
