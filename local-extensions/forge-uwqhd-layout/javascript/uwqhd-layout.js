// ForgeNEO classic prompt layout. Keep the real Gradio controls and event bindings.
(() => {
    'use strict';
    const wide = matchMedia('(min-width: 1500px) and (min-height: 620px)');

    function separator(host, name) {
        const bar = document.createElement('div');
        bar.className = 'resize-handle uwqhd-splitter';
        bar.tabIndex = 0;
        bar.setAttribute('role', 'separator');
        bar.setAttribute('aria-label', '設定欄と生成プレビューの幅');
        bar.setAttribute('aria-orientation', 'vertical');
        bar.setAttribute('aria-controls', name + '_prompt_container ' + name + '_results');
        bar.setAttribute('aria-valuemin', '36');
        bar.setAttribute('aria-valuemax', '60');
        let start = null;
        let ratio = 50;
        function adjust(v) {
            ratio = Math.max(36, Math.min(60, v));
            host.style.setProperty('--uwqhd-left', ratio + '%');
            bar.setAttribute('aria-valuenow', String(Math.round(ratio)));
        }
        adjust(50);
        bar.addEventListener('dblclick', () => adjust(50));
        bar.addEventListener('keydown', e => {
            const next = {ArrowLeft: ratio - 2, ArrowRight: ratio + 2, Home: 36, End: 60, Enter: 50};
            if (!Object.hasOwn(next, e.key)) return;
            e.preventDefault();
            e.stopPropagation();
            adjust(next[e.key]);
        });
        bar.addEventListener('pointerdown', e => {
            if (e.button !== 0 || !e.isPrimary) return;
            e.preventDefault();
            bar.setPointerCapture(e.pointerId);
            start = {x: e.clientX, ratio, width: host.clientWidth};
        });
        bar.addEventListener('pointermove', e => {
            if (start && bar.hasPointerCapture(e.pointerId)) {
                adjust(start.ratio + (e.clientX - start.x) * 100 / start.width);
            }
        });
        bar.addEventListener('lostpointercapture', () => { start = null; });
        return bar;
    }

    function configure(name) {
        const app = gradioApp();
        const find = suffix => app.getElementById(name + '_' + suffix);
        const top = find('toprow'), tabs = find('extra_tabs');
        const actions = find('actions_column'), results = find('results');
        const root = top?.parentElement, row = results?.parentElement;

        // Leave Compact mode and other modified layouts alone.
        if (!root || !tabs || !row || !actions || !find('prompt_container') ||
            tabs.parentElement !== root || actions.parentElement !== top ||
            !tabs.contains(row) || !row.classList.contains('resize-handle-row') ||
            !actions.contains(find('generate')) || !results.contains(find('gallery'))) return;

        const rail = document.createElement('div');
        rail.className = 'uwqhd-rail';
        const divider = separator(root, name);
        const slotA = document.createComment('ForgeNEO actions');
        const slotB = document.createComment('ForgeNEO results');
        function layout() {
            if (!root.isConnected) {
                wide.removeEventListener('change', layout);
                return;
            }
            if (wide.matches === rail.isConnected) return;
            if (wide.matches) {
                root.classList.add('uwqhd-grid');
                row.classList.add('uwqhd-source');
                actions.before(slotA);
                results.before(slotB);
                root.append(divider, rail);
                rail.append(actions, results);
            } else {
                slotA.replaceWith(actions);
                slotB.replaceWith(results);
                rail.remove();
                divider.remove();
                row.classList.remove('uwqhd-source');
                root.classList.remove('uwqhd-grid');
            }
        }
        wide.addEventListener('change', layout);
        layout();
    }

    onUiLoaded(() => {
        // Let Forge finish binding the native splitter before changing the layout.
        requestAnimationFrame(() => {
            configure('txt2img');
            configure('img2img');
        });
    });
})();
