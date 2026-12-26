/**
 * FastStrap - Automatic Initialization Script
 *
 * Initializes Bootstrap Tooltips/Popovers, ToggleGroups, TextClamp,
 * FocusTraps, SearchableSelect, DateRangePresets, InfiniteScroll,
 * SSETargets, Mermaid diagrams, OTP groups, Tags, SwapOnEvent,
 * and KaTeX math rendering.
 *
 * Re-runs on htmx:afterSwap for dynamic content.
 * Minified version available in faststrap-init.min.js.
 */
document.addEventListener('DOMContentLoaded', () => {
    const findAll = (scope, selector) => {
        const found = [];
        if (scope && scope.matches && scope.matches(selector)) found.push(scope);
        if (scope && scope.querySelectorAll) found.push(...scope.querySelectorAll(selector));
        return found;
    };

    const initSplitPanes = (scope) => {
        findAll(scope, '.faststrap-split-pane').forEach(container => {
            if (container.dataset.fsSplitInit === 'true') return;
            const left = container.querySelector(':scope > .faststrap-split-pane-left');
            const divider = container.querySelector(':scope > .faststrap-split-pane-divider');
            const right = container.querySelector(':scope > .faststrap-split-pane-right');
            if (!left || !divider || !right) return;
            container.dataset.fsSplitInit = 'true';

            const axis = () => getComputedStyle(container).flexDirection === 'column' ? 'y' : 'x';
            const size = () => axis() === 'y' ? container.clientHeight : container.clientWidth;
            const limit = (value, dimension) => {
                const amount = parseFloat(value);
                if (!Number.isFinite(amount)) return 0;
                return value.trim().endsWith('%') ? amount : dimension ? (amount / dimension) * 100 : 0;
            };
            const initial = (container.dataset.fsSplitRatio || '30/70').split('/');
            let ratio = parseFloat(initial[0]) || 30;
            let collapsed = container.dataset.fsSplitCollapsed === 'true';
            const leftContent = left.querySelector('.faststrap-split-pane-left-content');
            const apply = (requested) => {
                const dimension = size();
                const min = limit(container.dataset.fsSplitMinLeft || '200px', dimension);
                const max = limit(container.dataset.fsSplitMaxLeft || '50%', dimension) || 100;
                ratio = Math.max(min, Math.min(max, requested));
                const vertical = axis() === 'y';
                const property = vertical ? 'height' : 'width';
                const basis = `calc(${ratio}% - 0.375rem)`;
                left.style.flex = collapsed ? '0 0 0px' : `0 0 ${basis}`;
                right.style.flex = '1 1 0';
                left.style[property] = collapsed ? '0px' : basis;
                if (leftContent) leftContent.hidden = collapsed;
                right.style[property] = `calc(${100 - ratio}% - 0.375rem)`;
                divider.setAttribute('aria-orientation', vertical ? 'horizontal' : 'vertical');
                divider.setAttribute('aria-valuenow', String(Math.round(ratio)));
                divider.setAttribute('aria-valuemin', String(Math.ceil(min)));
                divider.setAttribute('aria-valuemax', String(Math.floor(max)));
            };
            apply(ratio);

            const toggle = container.querySelector('[data-fs-split-toggle="true"]');
            if (toggle) {
                toggle.addEventListener('click', () => {
                    collapsed = !collapsed;
                    toggle.setAttribute('aria-expanded', String(!collapsed));
                    toggle.textContent = collapsed ? 'Expand pane' : 'Collapse pane';
                    apply(ratio);
                });
            }

            let dragStart = null;
            const position = event => event.touches ? (axis() === 'y' ? event.touches[0].clientY : event.touches[0].clientX) : (axis() === 'y' ? event.clientY : event.clientX);
            const onMove = event => {
                if (dragStart === null) return;
                if (event.cancelable) event.preventDefault();
                apply(dragStart.ratio + ((position(event) - dragStart.position) / Math.max(1, size())) * 100);
            };
            const onEnd = () => {
                dragStart = null;
                document.removeEventListener('mousemove', onMove);
                document.removeEventListener('mouseup', onEnd);
                document.removeEventListener('touchmove', onMove);
                document.removeEventListener('touchend', onEnd);
            };
            const onStart = event => {
                dragStart = { position: position(event), ratio };
                document.addEventListener('mousemove', onMove);
                document.addEventListener('mouseup', onEnd, { once: true });
                document.addEventListener('touchmove', onMove, { passive: false });
                document.addEventListener('touchend', onEnd, { once: true });
            };
            divider.addEventListener('mousedown', onStart);
            divider.addEventListener('touchstart', onStart, { passive: true });
            divider.addEventListener('keydown', event => {
                const vertical = axis() === 'y';
                const decrease = vertical ? 'ArrowUp' : 'ArrowLeft';
                const increase = vertical ? 'ArrowDown' : 'ArrowRight';
                if (event.key === decrease || event.key === increase) {
                    event.preventDefault();
                    apply(ratio + (event.key === increase ? 5 : -5));
                }
            });
            if (typeof ResizeObserver === 'function') {
                const resizeObserver = new ResizeObserver(() => apply(ratio));
                resizeObserver.observe(container);
            }
        });
    };

    const initInlineEditors = (scope) => {
        findAll(scope, '.faststrap-inline-editor[data-fs-inline-editor-editing="true"]').forEach(editor => {
            if (editor.dataset.fsInlineCancelInit === 'true') return;
            editor.dataset.fsInlineCancelInit = 'true';
            const form = editor.querySelector('form');
            const display = editor.querySelector('[data-fs-inline-display="true"]');
            const cancel = editor.querySelector('[data-fs-inline-cancel="true"]');
            if (!form || !display || !cancel) return;
            cancel.addEventListener('click', () => {
                form.classList.add('d-none');
                display.classList.remove('d-none');
            });
            form.addEventListener('keydown', event => {
                if (event.key !== 'Escape') return;
                event.preventDefault();
                cancel.click();
            });
        });
    };

    const initInstallPrompts = (scope) => {
        findAll(scope, '[data-fs-install-prompt="true"]').forEach(root => {
            if (root.dataset.fsInstallInit === 'true') return;
            root.dataset.fsInstallInit = 'true';
            const toastEl = document.getElementById(root.dataset.fsInstallToastId || '');
            if (!toastEl || !window.bootstrap?.Toast) return;
            const toast = window.bootstrap.Toast.getOrCreateInstance(toastEl, { autohide: false });
            const standalone = window.matchMedia?.('(display-mode: standalone)').matches || window.navigator.standalone === true;
            if (standalone) return;
            const delay = Math.max(0, Number(root.dataset.fsInstallDelay) || 0);
            const ios = /iPad|iPhone|iPod/.test(navigator.userAgent) && !window.MSStream;
            if (ios) {
                window.setTimeout(() => {
                    if (!document.body.contains(root)) return;
                    toastEl.querySelector('.ios-instruction')?.classList.remove('d-none');
                    toast.show();
                }, delay);
                return;
            }
            const button = toastEl.querySelector('.android-instruction');
            const onInstallPrompt = event => {
                event.preventDefault();
                root.__fsDeferredInstallPrompt = event;
                if (!button) return;
                button.classList.remove('d-none');
                toast.show();
            };
            window.addEventListener('beforeinstallprompt', onInstallPrompt, { once: true });
            button?.addEventListener('click', async () => {
                const prompt = root.__fsDeferredInstallPrompt;
                if (!prompt) return;
                root.__fsDeferredInstallPrompt = null;
                await prompt.prompt();
                const result = await prompt.userChoice;
                if (result?.outcome === 'accepted') toast.hide();
            });
            root.addEventListener('htmx:beforeCleanupElement', () => {
                window.removeEventListener('beforeinstallprompt', onInstallPrompt);
            }, { once: true });
        });
    };
    const initBS = (scope) => {
        if (!window.bootstrap) return;
        // Tooltips
        findAll(scope, '[data-bs-toggle="tooltip"]')
             .forEach(el => new bootstrap.Tooltip(el));
        // Popovers
        findAll(scope, '[data-bs-toggle="popover"]')
             .forEach(el => new bootstrap.Popover(el));
        // Toasts
        const toasts = [];
        if (scope && scope.matches && scope.matches('.toast')) {
            toasts.push(scope);
        }
        if (scope && scope.querySelectorAll) {
            findAll(scope, '.toast').forEach(el => toasts.push(el));
        }
        toasts.forEach(el => {
            if (el.dataset.fsToastInit === 'true') return;
            el.dataset.fsToastInit = 'true';
            const delay = parseInt(el.dataset.bsDelay || '5000', 10);
            el.addEventListener('hidden.bs.toast', () => {
                if (document.body.contains(el)) el.remove();
            }, { once: true });
            new bootstrap.Toast(el, { delay }).show();
        });
    };

    const initToggleGroups = (scope) => {
        findAll(scope, '[data-fs-toggle-group="true"]').forEach(group => {
            if (group.dataset.fsToggleInit === 'true') return;
            group.dataset.fsToggleInit = 'true';

            const activeClass = group.dataset.fsActiveClass || 'active';
            const inputId = group.dataset.fsInputId;
            const hiddenInput = inputId ? document.getElementById(inputId) : null;

            const setActive = (btn) => {
                group.querySelectorAll('[data-fs-toggle-item="true"]').forEach(item => {
                    item.classList.remove(activeClass);
                    item.setAttribute('aria-pressed', 'false');
                    item.setAttribute('aria-current', 'false');
                });
                btn.classList.add(activeClass);
                btn.setAttribute('aria-pressed', 'true');
                btn.setAttribute('aria-current', 'true');
                if (hiddenInput) hiddenInput.value = btn.dataset.fsValue || '';
            };

            group.querySelectorAll('[data-fs-toggle-item="true"]').forEach(btn => {
                btn.addEventListener('click', () => setActive(btn));
            });
        });
    };

    const initTextClamp = (scope) => {
        findAll(scope, '[data-fs-text-clamp="true"]').forEach(container => {
            if (container.dataset.fsTextClampInit === 'true') return;
            container.dataset.fsTextClampInit = 'true';

            const btn = container.querySelector('[data-fs-text-toggle="true"]');
            const preview = container.querySelector('[data-fs-preview="true"]');
            const full = container.querySelector('[data-fs-full="true"]');
            if (!btn || !preview || !full) return;

            const expandLabel = btn.dataset.fsExpandLabel || 'Show more';
            const collapseLabel = btn.dataset.fsCollapseLabel || 'Show less';
            let expanded = false;

            btn.addEventListener('click', () => {
                expanded = !expanded;
                preview.classList.toggle('d-none', expanded);
                full.classList.toggle('d-none', !expanded);
                btn.textContent = expanded ? collapseLabel : expandLabel;
                btn.setAttribute('aria-expanded', expanded ? 'true' : 'false');
            });
        });
    };

    const initFocusTraps = (scope) => {
        const FOCUSABLE =
            'a[href], button:not([disabled]), textarea:not([disabled]), input:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])';
        const focusTrapStates = window.__fsFocusTrapStates || new WeakMap();
        window.__fsFocusTrapStates = focusTrapStates;

        const isVisible = (node) => {
            if (!(node instanceof HTMLElement)) return false;
            const style = window.getComputedStyle(node);
            return style.display !== 'none'
                && style.visibility !== 'hidden'
                && node.getClientRects().length > 0;
        };

        const getFocusable = (container) => {
            return Array.from(container.querySelectorAll(FOCUSABLE))
                .filter(node => isVisible(node));
        };

        const activateFocusTrap = (container) => {
            if (!isVisible(container)) return;

            const focusables = getFocusable(container);
            if (focusables.length === 0) return;

            const existing = focusTrapStates.get(container);
            if (existing && existing.active) return;

            const previous = document.activeElement instanceof HTMLElement
                ? document.activeElement
                : null;
            const first = focusables[0];
            const last = focusables[focusables.length - 1];

            const handler = (e) => {
                if (e.key !== 'Tab') return;

                const currentFocusables = getFocusable(container);
                if (currentFocusables.length === 0) return;

                const currentFirst = currentFocusables[0];
                const currentLast = currentFocusables[currentFocusables.length - 1];

                if (e.shiftKey && document.activeElement === currentFirst) {
                    e.preventDefault();
                    currentLast.focus();
                } else if (!e.shiftKey && document.activeElement === currentLast) {
                    e.preventDefault();
                    currentFirst.focus();
                }
            };

            container.addEventListener('keydown', handler);
            focusTrapStates.set(container, { active: true, handler, previous });

            const autofocusSelector = container.dataset.fsAutofocus;
            if (autofocusSelector) {
                const target = container.querySelector(autofocusSelector);
                if (isVisible(target)) {
                    target.focus();
                    return;
                }
            }

            first.focus();
        };

        const deactivateFocusTrap = (container) => {
            const state = focusTrapStates.get(container);
            if (!state || !state.active) return;

            container.removeEventListener('keydown', state.handler);
            state.active = false;
            focusTrapStates.set(container, state);

            if (state.previous && document.body.contains(state.previous)) {
                state.previous.focus();
            }
        };

        findAll(scope, '[data-fs-focus-trap="true"]').forEach(container => {
            if (container.dataset.fsFocusTrapInit === 'true') return;
            container.dataset.fsFocusTrapInit = 'true';

            const owner = container.closest('.modal, .offcanvas') || container;
            const ownerIsModal = owner.classList.contains('modal');
            const ownerIsOffcanvas = owner.classList.contains('offcanvas');

            if (ownerIsModal) {
                owner.addEventListener('shown.bs.modal', () => activateFocusTrap(container));
                owner.addEventListener('hidden.bs.modal', () => deactivateFocusTrap(container));
                if (owner.classList.contains('show')) {
                    activateFocusTrap(container);
                }
                return;
            }

            if (ownerIsOffcanvas) {
                owner.addEventListener('shown.bs.offcanvas', () => activateFocusTrap(container));
                owner.addEventListener('hidden.bs.offcanvas', () => deactivateFocusTrap(container));
                if (owner.classList.contains('show')) {
                    activateFocusTrap(container);
                }
                return;
            }

            activateFocusTrap(container);
        });
    };

    const initSearchableSelect = (scope) => {
        findAll(scope, '[data-fs-searchable-select="true"]').forEach(container => {
            if (container.dataset.fsSearchableInit === 'true') return;
            container.dataset.fsSearchableInit = 'true';

            container.addEventListener('click', (e) => {
                const option = e.target.closest('[data-fs-searchable-option="true"], [data-value]');
                if (!option || !container.contains(option)) return;
                if (option.hasAttribute('hx-on:click')) return;
                e.preventDefault();

                const selectId = option.dataset.fsSelectId || container.dataset.fsSelectId;
                const inputId = option.dataset.fsInputId || container.dataset.fsInputId;
                const resultsId = option.dataset.fsResultsId || container.dataset.fsResultsId;
                if (!selectId) return;

                const hiddenSelect = document.getElementById(selectId);
                if (!hiddenSelect) return;

                const value = option.dataset.fsValue || option.dataset.value || '';
                const label = option.dataset.fsLabel || (option.textContent || '').trim();

                hiddenSelect.innerHTML = '';
                const selectedOption = document.createElement('option');
                selectedOption.value = value;
                selectedOption.text = label;
                selectedOption.selected = true;
                hiddenSelect.appendChild(selectedOption);

                if (inputId) {
                    const input = document.getElementById(inputId);
                    if (input) input.value = label;
                }
                if (resultsId) {
                    const results = document.getElementById(resultsId);
                    if (results) results.innerHTML = '';
                }
            });
        });
    };

    const initDateRangePresets = (scope) => {
        findAll(scope, '[data-fs-date-range="true"]').forEach(form => {
            if (form.dataset.fsDateRangeInit === 'true') return;
            form.dataset.fsDateRangeInit = 'true';

            form.addEventListener('click', (e) => {
                const button = e.target.closest('[data-fs-date-preset="true"]');
                if (!button || !form.contains(button)) return;

                e.preventDefault();

                const startName = button.dataset.fsDateStartName;
                const endName = button.dataset.fsDateEndName;
                const startValue = button.dataset.fsDateStart || '';
                const endValue = button.dataset.fsDateEnd || '';

                const startInput = startName ? form.elements.namedItem(startName) : null;
                const endInput = endName ? form.elements.namedItem(endName) : null;

                if (startInput) startInput.value = startValue;
                if (endInput) endInput.value = endValue;

                if (button.dataset.fsDatePresetSubmit === 'true') {
                    if (typeof form.requestSubmit === 'function') {
                        form.requestSubmit();
                    } else {
                        form.submit();
                    }
                }
            });
        });
    };

    const initInfiniteScroll = (scope) => {
        findAll(scope, '[data-fs-infinite-scroll="true"]').forEach(el => {
            if (el.dataset.fsInfiniteInit === 'true') return;
            el.dataset.fsInfiniteInit = 'true';

            const margin = el.dataset.fsInfiniteMargin || '0px';
            if (!('IntersectionObserver' in window) || !window.htmx) {
                return;
            }

            const observer = new IntersectionObserver((entries) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) return;
                    window.htmx.trigger(el, 'faststrap:infinite-scroll');
                    observer.disconnect();
                });
            }, {
                root: null,
                rootMargin: `0px 0px ${margin} 0px`,
                threshold: 0,
            });

            observer.observe(el);

            const cleanup = new MutationObserver(() => {
                if (!document.body.contains(el)) {
                    observer.disconnect();
                    cleanup.disconnect();
                }
            });
            cleanup.observe(document.body, { childList: true, subtree: true });
        });
    };

    const initSseTargets = (scope) => {
        findAll(scope, '[data-fs-sse="true"]').forEach(el => {
            if (el.dataset.fsSseInit === 'true') return;
            el.dataset.fsSseInit = 'true';

            if (!window.EventSource) return;

            const endpoint = el.dataset.fsSseEndpoint;
            if (!endpoint) return;

            const eventName = el.dataset.fsSseEvent || 'message';
            const swap = el.dataset.fsSseSwap || 'inner';
            const targetSelector = el.dataset.fsSseTarget;
            const withCredentials = el.dataset.fsSseCredentials === 'true';
            const reconnect = el.dataset.fsSseReconnect !== 'false';
            const retryRaw = el.dataset.fsSseRetry;
            const retry = retryRaw ? parseInt(retryRaw, 10) : null;

            let connectionRoot = el;
            let target = el;
            if (targetSelector) {
                const candidate = document.querySelector(targetSelector);
                if (candidate) target = candidate;
            }

            const toFragment = (html) => {
                const template = document.createElement('template');
                template.innerHTML = html;
                return template.content;
            };

            const applySwap = (html) => {
                if (targetSelector && !document.body.contains(target)) {
                    const candidate = document.querySelector(targetSelector);
                    if (candidate) target = candidate;
                }

                switch (swap) {
                    case 'outer':
                    case 'replace':
                        {
                            const parent = target.parentNode;
                            if (!parent) return;

                            const marker = document.createElement('span');
                            marker.hidden = true;
                            marker.setAttribute('data-fs-sse-marker', 'true');
                            parent.insertBefore(marker, target);
                            target.remove();
                            marker.insertAdjacentHTML('afterend', html);
                            const replacement = marker.nextElementSibling;
                            marker.remove();

                            if (!replacement) {
                                if (source) source.close();
                                if (observer) observer.disconnect();
                                return;
                            }

                            const replacedConnectionRoot = target === connectionRoot;
                            target = replacement;
                            if (replacedConnectionRoot) {
                                connectionRoot = replacement;
                            }
                        }
                        break;
                    case 'before':
                        target.insertAdjacentHTML('beforebegin', html);
                        break;
                    case 'after':
                        target.insertAdjacentHTML('afterend', html);
                        break;
                    case 'append':
                        target.insertAdjacentHTML('beforeend', html);
                        break;
                    case 'prepend':
                        target.insertAdjacentHTML('afterbegin', html);
                        break;
                    default:
                        target.innerHTML = html;
                }
            };
            const handler = (evt) => {
                const data = evt.data ?? '';
                if (swap === 'text') {
                    target.textContent = data;
                    return;
                }
                applySwap(data);
            };

            let source = null;
            let reconnectTimer = null;
            let observer = null;

            const connect = () => {
                if (!document.body.contains(connectionRoot)) return;
                source = new EventSource(endpoint, { withCredentials });
                source.addEventListener(eventName, handler);
                source.onerror = () => {
                    if (!reconnect) {
                        source.close();
                        source = null;
                        return;
                    }

                    if (retry !== null && Number.isFinite(retry)) {
                        source.close();
                        source = null;
                        if (reconnectTimer) {
                            window.clearTimeout(reconnectTimer);
                        }
                        reconnectTimer = window.setTimeout(() => {
                            reconnectTimer = null;
                            connect();
                        }, retry);
                    }
                };
            };

            connect();

            observer = new MutationObserver(() => {
                if (!document.body.contains(connectionRoot)) {
                    if (source) {
                        source.close();
                        source = null;
                    }
                    if (reconnectTimer) {
                        window.clearTimeout(reconnectTimer);
                        reconnectTimer = null;
                    }
                    observer.disconnect();
                }
            });
            observer.observe(document.body, { childList: true, subtree: true });
        });
    };

    const initMermaid = (scope) => {
        if (!window.mermaid) return;

        const nodes = Array.from(findAll(scope, '[data-fs-mermaid="true"]'))
            .filter(el => el.dataset.fsMermaidInit !== 'true');
        if (nodes.length === 0) return;

        if (!window.__fsMermaidInit) {
            const first = nodes[0];
            const config = { startOnLoad: false };
            const theme = first.dataset.fsMermaidTheme;
            const security = first.dataset.fsMermaidSecurity;
            if (theme) config.theme = theme;
            if (security) config.securityLevel = security;
            try {
                window.mermaid.initialize(config);
            } catch (e) {
                return;
            }
            window.__fsMermaidInit = true;
        }

        try {
            if (window.mermaid.run) {
                window.mermaid.run({ nodes });
            } else if (window.mermaid.init) {
                window.mermaid.init(undefined, nodes);
            }
        } catch (e) {
            return;
        }

        nodes.forEach(el => {
            el.dataset.fsMermaidInit = 'true';
        });
    };

    // OTP Group auto-advance for multi-field OTP inputs
    const initOtpGroups = (scope) => {
        findAll(scope, '[data-fs-otp-group="true"]').forEach(group => {
            if (group.dataset.fsOtpInit === 'true') return;
            group.dataset.fsOtpInit = 'true';
            const inputs = group.querySelectorAll('.otp-digit-input');
            const aggregate = group.querySelector('[data-otp-aggregate="true"]');
            const syncAggregate = () => {
                if (aggregate) aggregate.value = Array.from(inputs, input => input.value).join('');
            };
            inputs.forEach((input, idx) => {
                input.addEventListener('input', (e) => {
                    const val = e.target.value.replace(/\D/g, '');
                    e.target.value = val.slice(-1);
                    syncAggregate();
                    if (val && idx < inputs.length - 1) {
                        inputs[idx + 1].focus();
                    }
                });
                input.addEventListener('keydown', (e) => {
                    if (e.key === 'Backspace' && !e.target.value && idx > 0) {
                        inputs[idx - 1].focus();
                    }
                });
                input.addEventListener('paste', (e) => {
                    e.preventDefault();
                    const pasted = (e.clipboardData || window.clipboardData).getData('text').replace(/\D/g, '');
                    for (let i = 0; i < Math.min(pasted.length, inputs.length); i++) {
                        inputs[i].value = pasted[i];
                    }
                    for (let i = pasted.length; i < inputs.length; i++) inputs[i].value = '';
                    syncAggregate();
                    const focusIdx = Math.min(pasted.length, inputs.length - 1);
                    inputs[focusIdx].focus();
                });
            });
        });
    };

    // Tag remove animation
    const initTags = (scope) => {
        findAll(scope, '[data-fs-tag="true"]').forEach(tag => {
            if (tag.dataset.fsTagInit === 'true') return;
            tag.dataset.fsTagInit = 'true';

            const removeBtn = tag.querySelector('.btn-close');
            if (!removeBtn) return;

            removeBtn.addEventListener('click', () => {
                if (tag.dataset.fsTagRemoving === 'true') return;
                tag.dataset.fsTagRemoving = 'true';
                tag.classList.add('faststrap-tag-exit');
                tag.addEventListener('animationend', () => {
                    if (document.body.contains(tag)) tag.remove();
                }, { once: true });
            });
        });
    };

    // SwapOnEvent: trigger HTMX swap from custom client events
    const initSwapOnEvent = (scope) => {
        findAll(scope, '[data-fs-swap-event]').forEach(el => {
            if (el.dataset.fsSwapInit === 'true') return;
            el.dataset.fsSwapInit = 'true';

            const eventName = el.dataset.fsSwapEvent;
            const target = el.dataset.fsSwapTarget || 'this';
            const swap = el.dataset.fsSwap || 'innerHTML';

            el.addEventListener(eventName, () => {
                if (!window.htmx) return;
                htmx.ajax('GET', el.dataset.fsSwapEndpoint || window.location.href, {
                    target,
                    swap,
                });
            });
        });
    };

    // KaTeX math auto-rendering for .faststrap-math elements
    const initMath = (scope) => {
        if (typeof renderMathInElement !== 'function') return;

        findAll(scope, '.faststrap-math').forEach(el => {
            if (el.dataset.fsMathInit === 'true') return;
            el.dataset.fsMathInit = 'true';

            const throwOnError = el.dataset.fsMathThrowOnError === 'true';

            try {
                renderMathInElement(el, {
                    throwOnError,
                    delimiters: [
                        {left: '$$', right: '$$', display: true},
                        {left: '\\(', right: '\\)', display: false},
                    ],
                });
            } catch (e) {
                // KaTeX will render the source as fallback text on error
            }
        });
    };

    // OfflineBanner auto-toggle via navigator.onLine
    const initOfflineBanners = (scope) => {
        const update = () => {
            const isOffline = typeof navigator !== 'undefined' && navigator.onLine === false;
            document.querySelectorAll('[data-fs-offline-banner="true"]').forEach(el => {
                el.classList.toggle('d-none', !isOffline);
            });
        };
        if (!window.__fsOfflineBound) {
            window.__fsOfflineBound = true;
            window.addEventListener('online', update);
            window.addEventListener('offline', update);
        }
        const hasBanner =
            (scope.matches && scope.matches('[data-fs-offline-banner="true"]')) ||
            (scope.querySelector && scope.querySelector('[data-fs-offline-banner="true"]'));
        if (hasBanner) {
            update();
        }
    };

    // CopyButton clipboard handler
    const initCopyButtons = (scope) => {
        const buttons = [];
        if (scope.matches && scope.matches('[data-fs-copy="true"]')) {
            buttons.push(scope);
        }
        if (scope.querySelectorAll) {
            findAll(scope, '[data-fs-copy="true"]').forEach(btn => buttons.push(btn));
        }
        buttons.forEach(btn => {
            if (btn.dataset.fsCopyInit === 'true') return;
            btn.dataset.fsCopyInit = 'true';
            btn.addEventListener('click', async () => {
                let value = btn.dataset.fsCopyText || '';
                if (!value && btn.dataset.fsCopyTarget) {
                    const targetEl = document.querySelector(btn.dataset.fsCopyTarget);
                    if (targetEl) {
                        value = 'value' in targetEl && targetEl.value !== undefined
                            ? String(targetEl.value)
                            : (targetEl.textContent || '');
                    }
                }
                if (!value || !navigator.clipboard || !navigator.clipboard.writeText) return;
                try {
                    await navigator.clipboard.writeText(value);
                    const labelEl = btn.querySelector('[data-fs-copy-label="true"]');
                    if (labelEl) {
                        const orig = labelEl.textContent;
                        const copied = btn.dataset.fsCopyCopiedLabel || 'Copied!';
                        const timeout = parseInt(btn.dataset.fsCopyTimeout || '1800', 10);
                        labelEl.textContent = copied;
                        setTimeout(() => { labelEl.textContent = orig; }, timeout);
                    }
                } catch (_err) {
                    // Ignore clipboard permission denials
                }
            });
        });
    };

    // Initialize all modules on DOMContentLoaded
    initBS(document);
    initToggleGroups(document);
    initTextClamp(document);
    initFocusTraps(document);
    initSearchableSelect(document);
    initDateRangePresets(document);
    initInfiniteScroll(document);
    initSseTargets(document);
    initMermaid(document);
    initOtpGroups(document);
    initTags(document);
    initSwapOnEvent(document);
    initMath(document);
    initOfflineBanners(document);
    initCopyButtons(document);
    initSplitPanes(document);
    initInlineEditors(document);
    initInstallPrompts(document);

    // HTMX support: Re-initialize on content swap.
    // Cross-version: uses FaststrapHtmx bridge so this fires on htmx 2
    // (htmx:afterSwap) and htmx 4 (htmx:after:swap), with a normalized scope.
    const reinitAfterSwap = (evt) => {
        const scope = (window.FaststrapHtmx && window.FaststrapHtmx.swap(evt)) || evt.detail?.elt || document;
        initBS(scope);
        initToggleGroups(scope);
        initTextClamp(scope);
        initFocusTraps(scope);
        initSearchableSelect(scope);
        initDateRangePresets(scope);
        initInfiniteScroll(scope);
        initSseTargets(scope);
        initMermaid(scope);
        initOtpGroups(scope);
        initTags(scope);
        initSwapOnEvent(scope);
        initMath(scope);
        initOfflineBanners(scope);
        initCopyButtons(scope);
        initSplitPanes(scope);
        initInlineEditors(scope);
        initInstallPrompts(scope);
    };
    if (window.FaststrapHtmx) {
        window.FaststrapHtmx.onSwap(reinitAfterSwap);
    } else if (document.body) {
        document.body.addEventListener('htmx:afterSwap', reinitAfterSwap);
    }
    if (document.body) {
        document.body.addEventListener('htmx:oobAfterSwap', (evt) => {
            const target = evt.detail?.target || evt.target || document;
            reinitAfterSwap({ detail: { elt: target } });
        });
    }
});
