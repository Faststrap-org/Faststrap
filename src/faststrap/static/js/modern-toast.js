/**
 * FastStrap - ModernToast Runtime
 *
 * Provides auto-dismiss, keyboard dismiss, pause-on-hover, swipe-to-dismiss,
 * and queue management for ModernToast components.
 *
 * Loaded only when ModernToast or ModernToastStack is used.
 */

(() => {
  'use strict';

  const TOAST_KEY = 'fsModernToast';
  const STACK_KEY = 'fsModernToastStack';
  const DISMISS_REASONS = { MANUAL: 'manual', AUTO: 'auto', ESCAPE: 'escape', SWIPE: 'swipe' };

  const readNumber = (value, fallback) => {
    if (value === undefined || value === null || value === '') return fallback;
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : fallback;
  };

  // ── Toast instance management ──────────────────────────────────────────

  const toastInstances = new Map();
  let toastIdCounter = 0;

  const registerToast = (el) => {
    const id = `modern-toast-${++toastIdCounter}`;
    el.dataset[TOAST_KEY] = id;
    const instance = {
      id,
      el,
      timer: null,
      remaining: readNumber(el.dataset.fsDuration, 4000),
      paused: false,
      startTime: 0,
      pauseTime: 0,
      dismissed: false,
    };
    toastInstances.set(id, instance);
    return instance;
  };

  const startTimer = (instance) => {
    if (instance.remaining <= 0) return;
    instance.startTime = Date.now();
    instance.timer = setTimeout(() => {
      dismissToast(instance.el, DISMISS_REASONS.AUTO);
    }, instance.remaining);
  };

  const pauseTimer = (instance) => {
    if (!instance.timer || instance.paused) return;
    clearTimeout(instance.timer);
    instance.timer = null;
    instance.remaining -= Date.now() - instance.startTime;
    instance.paused = true;
    instance.pauseTime = Date.now();
  };

  const resumeTimer = (instance) => {
    if (!instance.paused || instance.dismissed) return;
    instance.paused = false;
    if (instance.remaining <= 0) {
      dismissToast(instance.el, DISMISS_REASONS.AUTO);
      return;
    }
    startTimer(instance);
  };

  const prefersReducedMotion = () =>
    typeof window !== 'undefined' &&
    typeof window.matchMedia === 'function' &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ?? Stack queue management ??????????????????????????????????????????????

  const stackOf = (el) => el.closest('[data-fs-modern-toast-stack]');
  const stackQueues = new Map();

  const visibleCount = (stack) =>
    stack.querySelectorAll(
      '.faststrap-modern-toast:not(.faststrap-modern-toast-queued):not(.faststrap-modern-toast-exit)',
    ).length;

  const removeFromQueue = (stack, el) => {
    const queue = stackQueues.get(stack);
    if (!queue || !queue.length) return false;
    const idx = queue.indexOf(el);
    if (idx === -1) return false;
    queue.splice(idx, 1);
    return true;
  };

  const dequeueNext = (stack) => {
    const queue = stackQueues.get(stack);
    if (!queue || !queue.length) return;
    while (queue.length) {
      const next = queue.shift();
      if (!next || !document.body.contains(next)) continue;
      next.classList.remove('faststrap-modern-toast-queued');
      const instance = toastInstances.get(next.dataset[TOAST_KEY]);
      if (instance && !instance.dismissed) {
        if (instance.paused) resumeTimer(instance);
        else if (instance.remaining > 0 && !instance.timer) startTimer(instance);
      }
      break;
    }
  };

  const enqueueToast = (el) => {
    const stack = stackOf(el);
    if (!stack) return false;
    const max = readNumber(stack.dataset.fsMaxVisible, 5);
    if (max > 0 && visibleCount(stack) > max) {
      let queue = stackQueues.get(stack);
      if (!queue) {
        queue = [];
        stackQueues.set(stack, queue);
      }
      el.classList.add('faststrap-modern-toast-queued');
      queue.push(el);
      const instance = toastInstances.get(el.dataset[TOAST_KEY]);
      if (instance) pauseTimer(instance);
      return true;
    }
    return false;
  };

  const dismissToast = (el, reason) => {
    const id = el.dataset[TOAST_KEY];
    const instance = toastInstances.get(id);
    if (!instance || instance.dismissed) return;
    instance.dismissed = true;
    if (instance.timer) clearTimeout(instance.timer);

    const detail = { id: el.id || null, reason, element: el };
    el.dispatchEvent(new CustomEvent('faststrap:toast-dismiss', {
      bubbles: true,
      detail,
    }));
    const dismissEvent = el.dataset.fsDismissEvent;
    if (dismissEvent && dismissEvent !== 'faststrap:toast-dismiss') {
      el.dispatchEvent(new CustomEvent(dismissEvent, {
        bubbles: true,
        detail,
      }));
    }

    const stack = stackOf(el);
    if (stack) {
      const wasQueued = removeFromQueue(stack, el);
      if (!wasQueued) dequeueNext(stack);
    }

    toastInstances.delete(id);

    if (prefersReducedMotion() || el.dataset.fsAnimation === 'none') {
      if (document.body.contains(el)) el.remove();
      return;
    }

    el.classList.add('faststrap-modern-toast-exit');
    const onAnimationEnd = () => {
      el.removeEventListener('animationend', onAnimationEnd);
      if (document.body.contains(el)) el.remove();
    };
    el.addEventListener('animationend', onAnimationEnd);

    // Fallback removal if animationend does not fire
    setTimeout(() => {
      el.removeEventListener('animationend', onAnimationEnd);
      if (document.body.contains(el)) el.remove();
    }, 500);
  };

  const dismissAll = () => {
    Array.from(toastInstances.values()).forEach((instance) => {
      if (!instance.dismissed) dismissToast(instance.el, DISMISS_REASONS.MANUAL);
    });
    toastInstances.clear();
    stackQueues.clear();
  };

  // ── Initialization ─────────────────────────────────────────────────────

  const initModernToasts = (scope = document) => {
    const selector = '[data-fs-modern-toast="true"]';
    const elements = [];
    if (scope && typeof scope.matches === 'function' && scope.matches(selector)) {
      elements.push(scope);
    }
    if (scope && typeof scope.querySelectorAll === 'function') {
      scope.querySelectorAll(selector).forEach((el) => elements.push(el));
    }

    elements.forEach((el) => {
      if (el.dataset.fsModernToastInit === 'true') return;
      el.dataset.fsModernToastInit = 'true';

      const dedupeKey = el.dataset.fsDedupeKey;
      if (dedupeKey) {
        document.querySelectorAll('[data-fs-modern-toast="true"][data-fs-dedupe-key]').forEach((existing) => {
          if (existing !== el && existing.dataset.fsDedupeKey === dedupeKey) {
            dismissToast(existing, DISMISS_REASONS.MANUAL);
          }
        });
      }

      const instance = registerToast(el);
      const duration = readNumber(el.dataset.fsDuration, 4000);
      const queued = enqueueToast(el);
      if (!queued && duration > 0) startTimer(instance);

      const pauseOnHover = el.dataset.fsPauseOnHover !== 'false';

      if (pauseOnHover) {
        el.addEventListener('mouseenter', () => pauseTimer(instance));
        el.addEventListener('mouseleave', () => resumeTimer(instance));
        el.addEventListener('focusin', () => pauseTimer(instance));
        el.addEventListener('focusout', (e) => {
          if (e.relatedTarget && el.contains(e.relatedTarget)) return;
          resumeTimer(instance);
        });
      }

      const escapeHandler = (e) => {
        if (e.key === 'Escape') {
          e.preventDefault();
          dismissToast(el, DISMISS_REASONS.ESCAPE);
        }
      };
      el.addEventListener('keydown', escapeHandler);
      el.dataset.fsEscapeHandler = 'true';

      // Dismiss controls (close button, etc.) anywhere inside the toast.
      const dismissControls = el.querySelectorAll('[data-fs-dismiss]');
      dismissControls.forEach((control) => {
        if (control.dataset.fsDismissInit === 'true') return;
        control.dataset.fsDismissInit = 'true';
        control.addEventListener('click', () => {
          dismissToast(el, DISMISS_REASONS.MANUAL);
        });
      });

      // Action specs dispatch named browser events without embedding arbitrary JS.
      const actionControls = el.querySelectorAll('[data-fs-action-event]');
      actionControls.forEach((control) => {
        if (control.dataset.fsActionEventInit === 'true') return;
        control.dataset.fsActionEventInit = 'true';
        control.addEventListener('click', () => {
          const eventName = control.dataset.fsActionEvent;
          if (!eventName) return;
          control.dispatchEvent(new CustomEvent(eventName, {
            bubbles: true,
            detail: { toast: el, action: control },
          }));
        });
      });

      let startX = 0;
      let startY = 0;
      let currentDiff = 0;
      let swiping = false;
      let axisLocked = null;
      const pos = el.dataset.fsPosition || 'bottom-right';
      const verticalSwipe = pos === 'top-center' || pos === 'bottom-center';

      const resetSwipe = () => {
        swiping = false;
        axisLocked = null;
        currentDiff = 0;
        el.style.transition = '';
        el.style.transform = '';
        el.style.opacity = '';
      };

      const startDrag = (x, y) => {
        startX = x;
        startY = y;
        currentDiff = 0;
        swiping = true;
        axisLocked = null;
        if (pauseOnHover) pauseTimer(instance);
      };

      const moveDrag = (x, y) => {
        if (!swiping) return;
        const dx = x - startX;
        const dy = y - startY;
        if (!axisLocked && (Math.abs(dx) > 8 || Math.abs(dy) > 8)) {
          axisLocked = verticalSwipe
            ? (Math.abs(dy) >= Math.abs(dx) ? 'y' : 'ignore')
            : (Math.abs(dx) >= Math.abs(dy) ? 'x' : 'ignore');
        }
        if (axisLocked === 'ignore' || !axisLocked) return;
        currentDiff = axisLocked === 'y' ? dy : dx;
        el.style.transition = 'none';
        el.style.transform = axisLocked === 'y'
          ? `translateY(${currentDiff}px)`
          : `translateX(${currentDiff}px)`;
        el.style.opacity = String(Math.max(0, 1 - Math.abs(currentDiff) / 220));
      };

      const endDrag = () => {
        if (!swiping) return;
        const diff = currentDiff;
        const threshold = axisLocked === 'y' ? 50 : 80;
        resetSwipe();
        if (Math.abs(diff) > threshold) {
          dismissToast(el, DISMISS_REASONS.SWIPE);
        } else if (pauseOnHover) {
          resumeTimer(instance);
        }
      };

      if ('PointerEvent' in window) {
        el.addEventListener('pointerdown', (e) => {
          if (e.button !== 0 || e.target.closest('button, a, input, select, textarea')) return;
          startDrag(e.clientX, e.clientY);
        });
        el.addEventListener('pointermove', (e) => moveDrag(e.clientX, e.clientY));
        el.addEventListener('pointerup', endDrag);
        el.addEventListener('pointercancel', () => {
          resetSwipe();
          if (pauseOnHover) resumeTimer(instance);
        });
      } else {
        el.addEventListener('touchstart', (e) => startDrag(e.touches[0].clientX, e.touches[0].clientY), { passive: true });
        el.addEventListener('touchmove', (e) => moveDrag(e.touches[0].clientX, e.touches[0].clientY), { passive: true });
        el.addEventListener('touchend', endDrag);
        el.addEventListener('touchcancel', () => {
          resetSwipe();
          if (pauseOnHover) resumeTimer(instance);
        });
      }
    });
  };

  // ── Public API ──────────────────────────────────────────────────────────

  const ensureStack = (position = 'bottom-right') => {
    let stack = document.querySelector('[data-fs-modern-toast-stack="true"]');
    if (!stack) {
      stack = document.createElement('div');
      stack.className = 'faststrap-modern-toast-stack position-fixed d-grid gap-2 bottom-0 end-0';
      stack.dataset.fsModernToastStack = 'true';
      stack.dataset.fsPosition = position;
      stack.dataset.fsMaxVisible = '5';
      stack.style.cssText = 'z-index: var(--fs-toast-z-index, 1080); padding: var(--fs-toast-offset, 16px);';
      document.body.appendChild(stack);
    }
    return stack;
  };

  const showToast = ({ title = '', message = '', intent = 'info', duration = 4000, dedupeKey = null } = {}) => {
    const stack = ensureStack();
    const el = document.createElement('div');
    const bsColor = { success: 'success', warning: 'warning', info: 'info', error: 'danger', loading: 'primary' }[intent] || 'info';
    el.className = `faststrap-modern-toast d-flex gap-3 border p-3 position-relative overflow-hidden rounded-4 shadow-lg faststrap-modern-toast-glass border-${bsColor}`;
    el.setAttribute('role', intent === 'error' || intent === 'warning' ? 'alert' : 'status');
    el.setAttribute('aria-live', intent === 'error' || intent === 'warning' ? 'assertive' : 'polite');
    el.setAttribute('aria-atomic', 'true');
    el.dataset.fsModernToast = 'true';
    el.dataset.fsIntent = intent;
    el.dataset.fsPosition = stack.dataset.fsPosition || 'bottom-right';
    el.dataset.fsDuration = String(duration === 'infinite' ? 0 : duration);
    el.dataset.fsAnimation = 'slide';
    el.dataset.fsPauseOnHover = 'true';
    el.dataset.fsDismiss = 'true';
    if (dedupeKey) el.dataset.fsDedupeKey = dedupeKey;

    const bodyWrap = document.createElement('div');
    bodyWrap.className = 'flex-grow-1 min-w-0';
    const titleEl = document.createElement('span');
    titleEl.className = 'fw-semibold d-block';
    titleEl.textContent = title;
    bodyWrap.appendChild(titleEl);
    if (message) {
      const msgEl = document.createElement('p');
      msgEl.className = 'small text-muted mb-0';
      msgEl.textContent = message;
      bodyWrap.appendChild(msgEl);
    }
    el.appendChild(bodyWrap);

    const closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.className = 'btn-close';
    closeBtn.setAttribute('aria-label', 'Dismiss notification');
    closeBtn.dataset.fsDismiss = 'true';
    el.appendChild(closeBtn);

    stack.prepend(el);
    initModernToasts(el);
    return el;
  };

  window.FaststrapModernToast = {
    show: showToast,
    dismiss: (el) => {
      const target = typeof el === 'string' ? document.querySelector(el) : el;
      if (target) dismissToast(target, DISMISS_REASONS.MANUAL);
    },
    dismissAll,
    registerToast,
    DISMISS_REASONS,
  };

  // ── Boot ────────────────────────────────────────────────────────────────

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => initModernToasts());
  } else {
    initModernToasts();
  }

  // Re-scan swapped content on both htmx 2 and htmx 4 (bridge-normalized scope).
  const rescope = (event, elt) => initModernToasts(elt || document);
  if (window.FaststrapHtmx) {
    window.FaststrapHtmx.onSwap(rescope);
  } else {
    document.addEventListener('htmx:afterSwap', (event) => initModernToasts(event.target));
  }
  document.addEventListener('htmx:oobAfterSwap', (event) => {
    initModernToasts(event.detail?.target || event.target || document);
  });
  document.addEventListener('fs:toast', (event) => {
    if (event.detail && typeof event.detail === 'object') showToast(event.detail);
  });
})();
