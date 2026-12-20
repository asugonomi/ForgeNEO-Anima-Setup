if ("undefined" === typeof arsp__ar_button_titles) {
	arsp__ar_button_titles = {};
}

arsp__ar_button_titles[" \u{1F513}"] = 'Toggle to lock the "average" width/height values in the UI\nIt is recommended to "Lock" when switching between ARs in "Offset" mode.\n\n\u{1F512} = Locked\n\u{1F513} = Unlocked';
arsp__ar_button_titles[" \u{025AD}"] = 'For "Offset mode" (default):\n\u{025AF} = Portrait resolutions\n\u{025AD} = Landscape resolutions\n\nFor "One Dimension" mode:\n\u{025AD} = Modify Width\n\u{025AF} = Modify Height';
arsp__ar_button_titles[" \u{02B83}"] = 'Toggle the Mode for updating resolution.\nResolution is always rounded to precision (default 64px).\n\n\u{02B83} = "Offset" updates both Width/Height from the average current resolution\n\u{02B85} = "One Dimension" changes only Width or Height';
arsp__ar_button_titles[" \u{02139}"] = 'Show the Information panel including additional settings.'
arsp__ar_button_titles[" \u{02BC5}"] = 'Hide the Information panel.'

onUiLoaded(function arspBindButtons() {
    const app = gradioApp();
    const cfg = window.gradio_config;
    const sizes = window.arspFixedSizes;
    const shortcuts = new Map();
    for (const tab of ["txt2img", "img2img"]) {
        const box = app.getElementById("arsp__" + tab + "_container_aspect_ratio");
        if (!box) continue;
        const titles = () => {
            for (const b of box.querySelectorAll("button")) {
                const title = arsp__ar_button_titles[b.textContent] || arsp__ar_button_titles[" " + b.textContent.trim()];
                if (title && b.title !== title) b.title = title;
            }
        };
        titles();
        new MutationObserver(titles).observe(box, {childList: true, characterData: true, subtree: true});
        if (cfg?.version !== "4.40.0" || !Array.isArray(sizes)) continue;
        const row = "arsp__" + tab + "_row_resolutions";
        const buttons = cfg.components.filter(c => c.type === "button" && !c.props.elem_id && c.parent?.props.elem_id === row);
        const lock = cfg.components.find(c => c.props.elem_id === "arsp__arc_lock_button" &&
            c.parent?.props.elem_id === "arsp__" + tab + "_row_aspect_ratio");
        if (!lock || sizes.length !== buttons.length) continue;
        for (const [i, button] of buttons.entries()) {
            const [label, [width, height]] = sizes[i];
            if (label !== button.props.value || ![width, height].every(n => Number.isSafeInteger(n) && n > 0)) continue;
            const deps = cfg.dependencies.filter(d => d.targets.some(([id, event]) => id === button.id && event === "click"));
            if (deps.length !== 1) continue;
            const d = deps[0];
            if (!d.backend_fn || d.js || d.inputs.length !== 1 || d.outputs.length !== 3 ||
                d.inputs[0] !== d.outputs[0] || cfg.dependencies.some(x => x.trigger_after === d.id)) continue;
            const [avg, w, h] = d.outputs.map(id => cfg.components.find(c => c.id === id));
            if (avg?.type !== "number" || avg.props.interactive || avg.props.attached_events?.length ||
                w?.props.elem_id !== tab + "_width" || h?.props.elem_id !== tab + "_height") continue;
            shortcuts.set(button.id, {lock, avg, w, h, width, height});
        }
    }
    if (!shortcuts.size) return;
    // Match create_res_button_function. Keep Gradio's real values in sync for
    // Generate, subsequent ratio changes and other extensions in the same tick.
    app.addEventListener("gradio", e => {
        if (e.detail?.event !== "click" || cfg !== window.gradio_config) return;
        const preset = shortcuts.get(e.detail.id);
        if (!preset) return;
        const {lock, avg, w, h, width, height} = preset;
        if (![avg, w, h].every(c => typeof c.instance?.$set === "function") ||
            !["🔓", "🔒"].includes(lock.props.value)) return;
        const apply = (c, value) => {
            if (c.props.value === value) return;
            c.props.value = value;
            // The read-only average has no input listeners. Setting its output
            // flag would immediately reset it and invalidate the entire page.
            c.instance.$set(c === avg ? {value} : {value, value_is_output: true});
        };
        e.stopPropagation();
        if (lock.props.value === "🔓") apply(avg, Math.ceil((width + height) / 2));
        apply(w, width);
        apply(h, height);
    }, true);
});
