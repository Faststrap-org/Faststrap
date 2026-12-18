/**
 * FastStrap Motion — External CSP-Safe GSAP Runtime
 *
 * Wave 0 Foundation:
 * - Zero inline executable JS, zero eval/new Function (CSP-safe)
 * - Root + descendant mounting (fixes HTMX outerHTML swaps)
 * - Scoped gsap.context() + gsap.matchMedia() ownership & teardown
 * - HTMX 2 & HTMX 4 swap, OOB, append-safe, and history snapshot/restore lifecycle
 * - Progressive-enhancement anti-flash with bounded visibility failsafe
 * - Public API: window.FaststrapGsap = { init, destroy, refresh, register, get }
 */

(() => {
  'use strict';

  const PRESETS = {
    fade: { opacity: 0 },
    'fade-up': { opacity: 0, y: 24 },
    'fade-down': { opacity: 0, y: -24 },
    'slide-left': { opacity: 0, x: 32 },
    'slide-right': { opacity: 0, x: -32 },
    scale: { opacity: 0, scale: 0.96 },
    pop: { opacity: 0, scale: 0.92, y: 8 },
  };

  const SELECTOR =
    '[data-fs-gsap], [data-fs-gsap-scroll], [data-fs-gsap-effect], [data-fs-gsap-timeline], [data-fs-gsap-custom-ease], [data-fs-gsap-batch], [data-fs-gsap-split], [data-fs-gsap-scramble], [data-fs-gsap-text], [data-fs-gsap-draw], [data-fs-gsap-morph], [data-fs-gsap-motion-path], [data-fs-gsap-flip], [data-fs-gsap-draggable], [data-fs-gsap-observer], [data-fs-gsap-magnetic], [data-fs-gsap-smoother], [data-fs-gsap-quick-setter]';
  const CONTROL_SELECTOR = '[data-fs-gsap-control][data-fs-gsap-target]';
  const SCROLL_TO_SELECTOR = '[data-fs-gsap-scroll-to]';
  const FAILSAFE_TIMEOUT_MS = 1200;
  const pendingFlipStates = new WeakMap();

  // Element -> { ctx, id, effectName }
  const mounted = new WeakMap();
  // Keep track of mounted elements in a Set for destroy(root) / history cleanup
  // without leaking detached nodes (cleaned on destroy and pruned if disconnected).
  const activeElements = new Set();
  const interactiveBindings = new WeakMap();
  const namedInstances = new Map();
  const customEffects = new Map();
  const warnedMessages = new Set();

  let refreshRaf = null;
  let booted = false;

  const warnOnce = (key, message) => {
    if (warnedMessages.has(key)) return;
    warnedMessages.add(key);
    if (typeof console !== 'undefined' && typeof console.warn === 'function') {
      console.warn(`[FaststrapGsap] ${message}`);
    }
  };

  const readNumber = (value, fallback) => {
    if (value === undefined || value === null || value === '') return fallback;
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : fallback;
  };

  const parseJsonAttr = (raw, fallback) => {
    if (!raw) return fallback;
    try {
      const parsed = JSON.parse(raw);
      return parsed && typeof parsed === 'object' ? parsed : fallback;
    } catch (_err) {
      warnOnce(`bad-json:${raw}`, `Invalid JSON in GSAP attribute; leaving content visible.`);
      return fallback;
    }
  };

  const prefersReducedMotion = () =>
    typeof window !== 'undefined' &&
    typeof window.matchMedia === 'function' &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const revealElement = (el) => {
    if (!el || !el.style) return;
    if (el.style.opacity === '0') el.style.opacity = '';
    if (el.style.visibility === 'hidden') el.style.visibility = '';
    el.removeAttribute('data-fs-gsap-pending');
  };

  const emitEvent = (el, name, detail = {}) => {
    if (!el || typeof el.dispatchEvent !== 'function') return;
    el.dispatchEvent(
      new CustomEvent(name, {
        bubbles: true,
        detail: { element: el, ...detail },
      }),
    );
  };

  const collectTargets = (root) => {
    const scope = root && typeof root.querySelectorAll === 'function' ? root : document;
    const targets = [];
    if (scope !== document && typeof scope.matches === 'function' && scope.matches(SELECTOR)) {
      targets.push(scope);
    }
    scope.querySelectorAll(SELECTOR).forEach((el) => targets.push(el));
    return targets;
  };

  const collectInteractive = (root) => {
    const scope = root && typeof root.querySelectorAll === 'function' ? root : document;
    const selector = `${CONTROL_SELECTOR}, ${SCROLL_TO_SELECTOR}`;
    const elements = [];
    if (scope !== document && typeof scope.matches === 'function' && scope.matches(selector)) {
      elements.push(scope);
    }
    scope.querySelectorAll(selector).forEach((el) => elements.push(el));
    return elements;
  };

  const bindInteractive = (el, handler, event = 'click') => {
    const record = { handler, animation: null, event };
    el.addEventListener(event, handler);
    const records = interactiveBindings.get(el) || [];
    records.push(record);
    interactiveBindings.set(el, records);
    return record;
  };

  const getRequiredPlugins = (el) => {
    const raw = el.dataset.fsGsapPlugins || el.dataset.fsGsapPlugin || '';
    if (!raw.trim()) return [];
    return raw
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
  };

  const hasPlugin = (name) => {
    if (typeof window === 'undefined') return false;
    if (window[name]) return true;
    const gsap = window.gsap;
    if (gsap && gsap.plugins && gsap.plugins[name.charAt(0).toLowerCase() + name.slice(1)]) {
      return true;
    }
    return false;
  };

  const ensurePlugins = (el) => {
    const gsap = window.gsap;
    if (!gsap) return false;
    const required = getRequiredPlugins(el);
    for (const pluginName of required) {
      if (!hasPlugin(pluginName)) {
        warnOnce(
          `missing-plugin:${pluginName}`,
          `Plugin "${pluginName}" is not loaded. Pass plugins=("${pluginName}",) to add_gsap(app).`,
        );
        return false;
      }
      if (typeof gsap.registerPlugin === 'function' && window[pluginName]) {
        gsap.registerPlugin(window[pluginName]);
      }
    }
    return true;
  };

  const parseStagger = (raw) => {
    if (raw === undefined || raw === null || raw === '') return 0;
    const trimmed = String(raw).trim();
    if (trimmed.startsWith('{')) return parseJsonAttr(trimmed, 0);
    return readNumber(trimmed, 0);
  };

  const resolveStepTargets = (gsap, container, step) => {
    if (!step.target) return [];
    if (step.scope === 'global') return document.querySelectorAll(step.target);
    if (gsap && gsap.utils && typeof gsap.utils.selector === 'function') {
      return gsap.utils.selector(container)(step.target);
    }
    return container.querySelectorAll(step.target);
  };

  const resolveScrollConfig = (container, rawScroll) => {
    if (!rawScroll || typeof rawScroll !== 'object') return null;
    const st = { ...rawScroll };
    if (!st.trigger) {
      st.trigger = container;
    } else if (typeof st.trigger === 'string') {
      st.trigger = container.querySelector(st.trigger) || document.querySelector(st.trigger) || container;
    }
    if (typeof st.containerAnimation === 'string') {
      const anim = get(st.containerAnimation);
      if (anim) st.containerAnimation = anim;
      else delete st.containerAnimation;
    }
    return st;
  };

  const buildTimeline = (gsap, container, config, simpleMobile) => {
    const tlOpts = {
      repeat: config.repeat || 0,
      yoyo: Boolean(config.yoyo),
      paused: Boolean(config.paused),
      reversed: Boolean(config.reversed),
    };
    if (config.defaults) tlOpts.defaults = config.defaults;
    if (config.repeatDelay !== undefined) tlOpts.repeatDelay = config.repeatDelay;
    if (config.scrollTrigger && !simpleMobile) {
      const st = resolveScrollConfig(container, config.scrollTrigger);
      if (st) tlOpts.scrollTrigger = st;
    }

    const tl = gsap.timeline(tlOpts);
    if (config.timeScale !== undefined && typeof tl.timeScale === 'function') {
      tl.timeScale(config.timeScale);
    }

    const addItems = (targetTl, items) => {
      (items || []).forEach((item) => {
        if (item.type === 'label') {
          targetTl.addLabel(item.name, item.at !== undefined ? item.at : undefined);
          return;
        }
        if (item.type === 'timeline') {
          const childTl = buildTimeline(gsap, container, item, simpleMobile);
          targetTl.add(childTl, item.at !== undefined ? item.at : undefined);
          return;
        }
        const targets = resolveStepTargets(gsap, container, item);
        if (!targets || targets.length === 0) return;

        if (item.label) {
          targetTl.addLabel(item.label, item.at !== undefined ? item.at : undefined);
        }

        const preset = item.preset ? (PRESETS[item.preset] || PRESETS['fade-up']) : {};
        const stepVars = {
          ...preset,
          ...(item.vars || {}),
        };
        if (item.keyframes !== undefined) stepVars.keyframes = item.keyframes;
        if (item.duration !== undefined) stepVars.duration = simpleMobile ? Math.min(item.duration, 0.25) : item.duration;
        if (item.delay !== undefined) stepVars.delay = item.delay;
        if (item.ease !== undefined) stepVars.ease = item.ease;
        if (item.stagger !== undefined && !simpleMobile) stepVars.stagger = item.stagger;
        if (item.method === 'from' && stepVars.clearProps === undefined) {
          stepVars.clearProps = 'transform,opacity';
        }

        const pos = item.at !== undefined ? item.at : undefined;
        const method = item.method || 'from';
        if (method === 'fromTo') {
          const fromVars = { ...stepVars };
          const endVars = { ...(item.toVars || {}) };
          ['duration', 'delay', 'ease', 'stagger', 'repeat', 'repeatDelay', 'yoyo', 'overwrite', 'immediateRender', 'keyframes'].forEach((key) => {
            if (stepVars[key] !== undefined && endVars[key] === undefined) endVars[key] = stepVars[key];
            delete fromVars[key];
          });
          targetTl.fromTo(targets, fromVars, endVars, pos);
        } else if (typeof targetTl[method] === 'function') {
          targetTl[method](targets, stepVars, pos);
        }
      });
    };

    addItems(tl, config.steps);
    return tl;
  };

  const mountControls = (root) => {
    const scope = root && typeof root.querySelectorAll === 'function' ? root : document;
    const controls = [];
    if (scope !== document && typeof scope.matches === 'function' && scope.matches(CONTROL_SELECTOR)) {
      controls.push(scope);
    }
    scope.querySelectorAll(CONTROL_SELECTOR).forEach((el) => controls.push(el));

    controls.forEach((btn) => {
      if (btn.dataset.fsGsapControlInit === 'true') return;
      btn.dataset.fsGsapControlInit = 'true';
      const isRange = btn instanceof HTMLInputElement && btn.type === 'range';
      bindInteractive(btn, () => {
        const targetId = btn.dataset.fsGsapTarget;
        const action = btn.dataset.fsGsapControl;
        const tl = get(targetId);
        if (!tl || typeof tl[action] !== 'function') return;
        const rawVal = isRange ? btn.value : btn.dataset.fsGsapControlValue;
        if (rawVal !== undefined && rawVal !== '') {
          const num = Number(rawVal);
          tl[action](Number.isFinite(num) ? num : rawVal);
        } else {
          tl[action]();
        }
      }, isRange ? 'input' : 'click');
    });
  };

  const mountScrollTo = (root) => {
    const scope = root && typeof root.querySelectorAll === 'function' ? root : document;
    const links = [];
    if (scope !== document && typeof scope.matches === 'function' && scope.matches(SCROLL_TO_SELECTOR)) {
      links.push(scope);
    }
    scope.querySelectorAll(SCROLL_TO_SELECTOR).forEach((el) => links.push(el));

    links.forEach((btn) => {
      if (btn.dataset.fsGsapScrollToInit === 'true') return;
      btn.dataset.fsGsapScrollToInit = 'true';
      const record = bindInteractive(btn, (e) => {
        const spec = parseJsonAttr(btn.dataset.fsGsapScrollTo, null);
        if (!spec || spec.target === undefined) return;
        e.preventDefault();

        const targetEl = typeof spec.target === 'string' ? document.querySelector(spec.target) : null;
        if (prefersReducedMotion() || !window.gsap || !hasPlugin('ScrollToPlugin')) {
          if (targetEl && typeof targetEl.scrollIntoView === 'function') {
            targetEl.scrollIntoView({ behavior: 'auto' });
          } else if (typeof spec.target === 'number') {
            window.scrollTo(0, spec.target);
          }
          return;
        }
        if (window.ScrollToPlugin) window.gsap.registerPlugin(window.ScrollToPlugin);
        if (record.animation && typeof record.animation.kill === 'function') record.animation.kill();
        record.animation = window.gsap.to(window, {
          duration: readNumber(spec.duration, 0.8),
          ease: spec.ease || 'power2.inOut',
          scrollTo: {
            y: spec.target,
            offsetY: readNumber(spec.offsetY, 0),
            autoKill: spec.autoKill !== false,
          },
        });
      });
    });
  };

  const mountElement = (el) => {
    if (!el || mounted.has(el) || el.dataset.fsGsapInit === 'true') return;

    const gsap = typeof window !== 'undefined' ? window.gsap : null;
    if (!gsap) {
      revealElement(el);
      warnOnce('missing-gsap', 'GSAP is not loaded; leaving content visible.');
      return;
    }

    if (!ensurePlugins(el)) {
      revealElement(el);
      return;
    }

    el.dataset.fsGsapInit = 'true';

    if (el.dataset.fsGsapCustomEase && window.CustomEase && typeof window.CustomEase.create === 'function') {
      const easeSpec = parseJsonAttr(el.dataset.fsGsapCustomEase, null);
      if (easeSpec && easeSpec.name && easeSpec.path) {
        window.CustomEase.create(easeSpec.name, easeSpec.path);
      }
    }

    const isTimeline = el.dataset.fsGsapTimeline === 'true';
    const isBatch = Boolean(el.dataset.fsGsapBatch);
    const customName = el.dataset.fsGsapEffect;
    const presetName = el.dataset.fsGsap || 'fade-up';
    const instanceId = el.dataset.fsGsapId || el.id || null;
    const mobileMode = el.dataset.fsGsapMobile || 'full';
    const extraVars = parseJsonAttr(el.dataset.fsGsapVars, {});
    const toVars = parseJsonAttr(el.dataset.fsGsapToVars, {});
    const scrollSpec = parseJsonAttr(el.dataset.fsGsapScroll, null);
    const method = el.dataset.fsGsapMethod || 'from';

    if (!customName && !isTimeline && el.dataset.fsGsap && !PRESETS[presetName]) {
      warnOnce(
        `unknown-preset:${presetName}`,
        `Unknown preset "${presetName}"; falling back to "fade-up".`,
      );
    }

    // Bounded failsafe: never leave content hidden if GSAP stalls
    const failsafeTimer = setTimeout(() => {
      revealElement(el);
    }, readNumber(el.dataset.fsGsapTimeout, FAILSAFE_TIMEOUT_MS));

    let animationInstance = null;
    const ownedCleanups = [];
    const ownCleanup = (cleanup) => {
      if (typeof cleanup === 'function') ownedCleanups.push(cleanup);
    };

    let activeMediaActivation = null;
    const runInMedia = (simpleMobile) => {
      const activation = activeMediaActivation;
      // Magnetic pointer handling is orthogonal to the element's primary
      // animation declaration, so attach it before the feature dispatcher.
      if (el.dataset.fsGsapMagnetic) {
        const finePointer =
          typeof window.matchMedia === 'function' && window.matchMedia('(pointer: fine)').matches;
        if (finePointer && typeof gsap.quickTo === 'function') {
          const spec = parseJsonAttr(el.dataset.fsGsapMagnetic, {});
          const strength = readNumber(spec.strength, 0.35);
          const dur = readNumber(spec.duration, 0.35);
          const ease = spec.ease || 'power3.out';
          const qx = gsap.quickTo(el, 'x', { duration: dur, ease });
          const qy = gsap.quickTo(el, 'y', { duration: dur, ease });
          const onMove = (e) => {
            const rect = el.getBoundingClientRect();
            const dx = e.clientX - (rect.left + rect.width / 2);
            const dy = e.clientY - (rect.top + rect.height / 2);
            qx(dx * strength);
            qy(dy * strength);
          };
          const onLeave = () => {
            qx(0);
            qy(0);
          };
          el.addEventListener('pointermove', onMove);
          el.addEventListener('pointerleave', onLeave);
          ownCleanup(() => {
            el.removeEventListener('pointermove', onMove);
            el.removeEventListener('pointerleave', onLeave);
            [qx, qy].forEach((quickTween) => {
              if (quickTween.tween && typeof quickTween.tween.kill === 'function') {
                quickTween.tween.kill();
              }
            });
          });
        }
      }

      if (isTimeline) {
        const config = parseJsonAttr(el.dataset.fsGsapConfig, {});
        const tl = buildTimeline(gsap, el, config, simpleMobile);
        if (config.paused || (config.scrollTrigger && !simpleMobile)) {
          clearTimeout(failsafeTimer);
        }
        if (config.onCompleteEvent && typeof tl.eventCallback === 'function') {
          tl.eventCallback('onComplete', () => {
            clearTimeout(failsafeTimer);
            revealElement(el);
            emitEvent(el, config.onCompleteEvent, { id: instanceId });
            emitEvent(el, 'fs:gsap:complete', { id: instanceId });
          });
        } else if (typeof tl.eventCallback === 'function') {
          tl.eventCallback('onComplete', () => {
            clearTimeout(failsafeTimer);
            revealElement(el);
            emitEvent(el, 'fs:gsap:complete', { id: instanceId });
          });
        }
        if (el.dataset.fsGsapDevtools === 'true' && window.GSDevTools && typeof window.GSDevTools.create === 'function') {
          window.GSDevTools.create({ animation: tl });
        }
        animationInstance = tl;
        return;
      }

      if (isBatch && window.ScrollTrigger && typeof window.ScrollTrigger.batch === 'function') {
        const batchSpec = parseJsonAttr(el.dataset.fsGsapBatch, {});
        const rawSel = (batchSpec.selector || ':scope > *').trim();
        const scopedSel = rawSel.startsWith('>') ? `:scope ${rawSel}` : rawSel;
        const targets = el.querySelectorAll(scopedSel);
        if (targets.length > 0) {
          const preset = PRESETS[batchSpec.preset || 'fade-up'] || PRESETS['fade-up'];
          const batchVars = {
            ...preset,
            duration: simpleMobile ? Math.min(readNumber(batchSpec.duration, 0.45), 0.25) : readNumber(batchSpec.duration, 0.45),
            ease: batchSpec.ease || 'power2.out',
            stagger: simpleMobile ? 0 : readNumber(batchSpec.stagger, 0.08),
            clearProps: 'transform,opacity',
          };
          const batchOpts = {
            start: batchSpec.start || 'top 85%',
            interval: readNumber(batchSpec.interval, 0.1),
            once: batchSpec.once !== false,
            onEnter: (batch) => gsap.from(batch, batchVars),
          };
          if (batchSpec.batchMax !== undefined) batchOpts.batchMax = batchSpec.batchMax;
          animationInstance = window.ScrollTrigger.batch(targets, batchOpts);
        }
        clearTimeout(failsafeTimer);
        return;
      }

      if (el.dataset.fsGsapSplit && window.SplitText) {
        const spec = parseJsonAttr(el.dataset.fsGsapSplit, {});
        const preset = PRESETS[spec.preset || 'fade-up'] || PRESETS['fade-up'];
        const animateSplit = (split) => {
          const targets =
            (spec.type && spec.type.includes('chars') && split.chars) ||
            (spec.type && spec.type.includes('words') && split.words) ||
            split.lines ||
            split.words ||
            split.chars ||
            [];
          if (!targets.length) return null;
          const vars = {
            ...preset,
            duration: simpleMobile ? Math.min(readNumber(spec.duration, 0.5), 0.25) : readNumber(spec.duration, 0.5),
            delay: readNumber(spec.delay, 0),
            ease: spec.ease || 'power2.out',
            stagger: simpleMobile ? 0 : readNumber(spec.stagger, 0.06),
            clearProps: 'transform,opacity',
          };
          if (spec.scrollTrigger && !simpleMobile) {
            const st = resolveScrollConfig(el, spec.scrollTrigger);
            if (st) vars.scrollTrigger = st;
          }
          return gsap.from(targets, vars);
        };
        const splitOpts = {
          type: spec.type || 'words',
          autoSplit: spec.autoSplit !== false,
          aria: 'auto',
        };
        if (!el.getAttribute('aria-label') && !el.querySelector('a, button')) {
          const fullText = (el.textContent || '').trim();
          if (fullText) {
            el.setAttribute('aria-label', fullText);
            ownCleanup(() => {
              if (el.getAttribute('aria-label') === fullText) el.removeAttribute('aria-label');
            });
          }
        }
        if (spec.mask) splitOpts.mask = spec.mask;
        let splitInstance = null;
        if (typeof window.SplitText.create === 'function') {
          splitOpts.onSplit = (self) => {
            animationInstance = animateSplit(self);
            if (activation) activation.instance = animationInstance;
            if (instanceId && animationInstance) namedInstances.set(instanceId, animationInstance);
            if (mountedRecord) mountedRecord.instance = animationInstance;
            return animationInstance;
          };
          splitInstance = window.SplitText.create(el, splitOpts);
        } else {
          splitInstance = new window.SplitText(el, splitOpts);
          animationInstance = animateSplit(splitInstance);
        }
        if (splitInstance && typeof splitInstance.revert === 'function') {
          ownCleanup(() => splitInstance.revert());
        }
        clearTimeout(failsafeTimer);
        revealElement(el);
        return;
      }

      if (el.dataset.fsGsapScramble) {
        const spec = parseJsonAttr(el.dataset.fsGsapScramble, {});
        const finalText = spec.text !== undefined ? String(spec.text) : (el.textContent || '');
        const scrambleVars = {
          duration: readNumber(spec.duration, 0.9),
          delay: readNumber(spec.delay, 0),
          scrambleText: {
            text: finalText,
            chars: spec.chars || 'upperAndLowerCase',
            speed: readNumber(spec.speed, 0.6),
            revealDelay: readNumber(spec.revealDelay, 0.1),
          },
          onComplete: () => {
            el.textContent = finalText;
            clearTimeout(failsafeTimer);
            revealElement(el);
          },
        };
        animationInstance = gsap.to(el, scrambleVars);
        return;
      }

      if (el.dataset.fsGsapText) {
        const spec = parseJsonAttr(el.dataset.fsGsapText, {});
        const targetText = String(spec.text || '');
        const delimiter = spec.delimiter !== undefined ? String(spec.delimiter) : '';
        const units = delimiter ? targetText.split(delimiter) : Array.from(targetText);
        const state = { count: 0 };
        const duration =
          Number.isFinite(Number(spec.speed)) && Number(spec.speed) > 0
            ? units.length / Number(spec.speed)
            : readNumber(spec.duration, 1.0);
        const textVars = {
          count: units.length,
          duration,
          delay: readNumber(spec.delay, 0),
          ease: 'none',
          onUpdate: () => {
            const n = Math.round(state.count);
            el.textContent = units.slice(0, n).join(delimiter);
          },
          onComplete: () => {
            el.textContent = targetText;
            clearTimeout(failsafeTimer);
            revealElement(el);
          },
        };
        if (spec.scrollTrigger && !simpleMobile) {
          const st = resolveScrollConfig(el, spec.scrollTrigger);
          if (st) textVars.scrollTrigger = st;
        }
        animationInstance = gsap.to(state, textVars);
        if (textVars.scrollTrigger) clearTimeout(failsafeTimer);
        return;
      }

      if (el.dataset.fsGsapDraw) {
        const spec = parseJsonAttr(el.dataset.fsGsapDraw, {});
        const drawTarget = el.tagName && el.tagName.toLowerCase() === 'svg'
          ? el.querySelectorAll('path, circle, rect, line, polyline, polygon')
          : el;
        const drawVars = {
          drawSVG: spec.to || '100%',
          duration: readNumber(spec.duration, 1.0),
          delay: readNumber(spec.delay, 0),
          ease: spec.ease || 'power2.inOut',
        };
        if (spec.stagger !== undefined) drawVars.stagger = readNumber(spec.stagger, 0);
        if (spec.scrollTrigger && !simpleMobile) {
          const st = resolveScrollConfig(el, spec.scrollTrigger);
          if (st) drawVars.scrollTrigger = st;
        }
        animationInstance = gsap.fromTo(drawTarget, { drawSVG: spec.from || '0%' }, drawVars);
        clearTimeout(failsafeTimer);
        return;
      }

      if (el.dataset.fsGsapMorph) {
        const spec = parseJsonAttr(el.dataset.fsGsapMorph, {});
        const morphVars = {
          morphSVG: spec.shapeIndex !== undefined ? { shape: spec.shape, shapeIndex: spec.shapeIndex } : spec.shape,
          duration: readNumber(spec.duration, 0.8),
          delay: readNumber(spec.delay, 0),
          ease: spec.ease || 'power2.inOut',
        };
        if (spec.scrollTrigger && !simpleMobile) {
          const st = resolveScrollConfig(el, spec.scrollTrigger);
          if (st) morphVars.scrollTrigger = st;
        }
        animationInstance = gsap.to(el, morphVars);
        clearTimeout(failsafeTimer);
        return;
      }

      if (el.dataset.fsGsapMotionPath) {
        const spec = parseJsonAttr(el.dataset.fsGsapMotionPath, {});
        const mpVars = {
          motionPath: spec.motionPath,
          duration: readNumber(spec.duration, 2.0),
          repeat: spec.repeat || 0,
          yoyo: Boolean(spec.yoyo),
          ease: spec.ease || 'none',
        };
        if (spec.scrollTrigger && !simpleMobile) {
          const st = resolveScrollConfig(el, spec.scrollTrigger);
          if (st) mpVars.scrollTrigger = st;
        }
        animationInstance = gsap.to(el, mpVars);
        clearTimeout(failsafeTimer);
        return;
      }

      if (el.dataset.fsGsapFlip && window.Flip) {
        const spec = parseJsonAttr(el.dataset.fsGsapFlip, {});
        const rawSel = (spec.targets || ':scope > *').trim();
        const scopedSel = rawSel.startsWith('>') ? `:scope ${rawSel}` : rawSel;
        const targets = el.querySelectorAll(scopedSel);
        const state = pendingFlipStates.get(el);
        if (state && targets.length > 0 && typeof window.Flip.from === 'function') {
          pendingFlipStates.delete(el);
          animationInstance = window.Flip.from(state, {
            targets,
            duration: simpleMobile ? 0.25 : readNumber(spec.duration, 0.5),
            ease: spec.ease || 'power2.inOut',
            stagger: simpleMobile ? 0 : readNumber(spec.stagger, 0.04),
            scale: spec.scale !== false,
            absolute: Boolean(spec.absolute),
            fade: spec.fade !== false,
          });
        }
        clearTimeout(failsafeTimer);
        return;
      }

      if (el.dataset.fsGsapDraggable && window.Draggable && typeof window.Draggable.create === 'function') {
        const spec = parseJsonAttr(el.dataset.fsGsapDraggable, {});
        const dragOpts = {
          type: spec.type || 'x,y',
          inertia: Boolean(spec.inertia),
          edgeResistance: readNumber(spec.edgeResistance, 0.65),
        };
        if (spec.bounds !== undefined) dragOpts.bounds = spec.bounds;
        if (spec.snap !== undefined) dragOpts.snap = spec.snap;
        if (spec.trigger !== undefined) dragOpts.trigger = spec.trigger;
        const created = window.Draggable.create(el, dragOpts);
        const dragInst = Array.isArray(created) ? created[0] : created;

        // Keyboard fallback (Q-03)
        if (!el.hasAttribute('tabindex')) el.setAttribute('tabindex', '0');
        let kx = Number(gsap.getProperty(el, 'x')) || 0;
        let ky = Number(gsap.getProperty(el, 'y')) || 0;
        const dragType = String(spec.type || 'x,y').toLowerCase();
        const canMoveX = dragType.includes('x');
        const canMoveY = dragType.includes('y');
        const step = readNumber(spec.keyboardStep, 24);
        const onKey = (e) => {
          if (e.key === 'ArrowRight' && canMoveX) kx += step;
          else if (e.key === 'ArrowLeft' && canMoveX) kx -= step;
          else if (e.key === 'ArrowDown' && canMoveY) ky += step;
          else if (e.key === 'ArrowUp' && canMoveY) ky -= step;
          else return;
          e.preventDefault();
          const keyboardVars = { duration: 0.2, ease: 'power2.out' };
          if (canMoveX) keyboardVars.x = kx;
          if (canMoveY) keyboardVars.y = ky;
          gsap.to(el, keyboardVars);
        };
        el.addEventListener('keydown', onKey);
        ownCleanup(() => {
          el.removeEventListener('keydown', onKey);
          if (dragInst && typeof dragInst.kill === 'function') dragInst.kill();
        });
        animationInstance = dragInst;
        clearTimeout(failsafeTimer);
        return;
      }

      if (el.dataset.fsGsapObserver && window.Observer && typeof window.Observer.create === 'function') {
        const spec = parseJsonAttr(el.dataset.fsGsapObserver, {});
        const obsOpts = {
          target: el,
          type: spec.type || 'wheel,touch,pointer',
          tolerance: readNumber(spec.tolerance, 10),
          preventDefault: Boolean(spec.preventDefault),
        };
        if (spec.onUpEvent) obsOpts.onUp = () => emitEvent(el, spec.onUpEvent);
        if (spec.onDownEvent) obsOpts.onDown = () => emitEvent(el, spec.onDownEvent);
        if (spec.onLeftEvent) obsOpts.onLeft = () => emitEvent(el, spec.onLeftEvent);
        if (spec.onRightEvent) obsOpts.onRight = () => emitEvent(el, spec.onRightEvent);
        const obs = window.Observer.create(obsOpts);
        ownCleanup(() => {
          if (obs && typeof obs.kill === 'function') obs.kill();
        });
        animationInstance = obs;
        clearTimeout(failsafeTimer);
        return;
      }

      if (el.dataset.fsGsapSmoother && window.ScrollSmoother && typeof window.ScrollSmoother.create === 'function') {
        const spec = parseJsonAttr(el.dataset.fsGsapSmoother, {});
        const smoother = window.ScrollSmoother.create({
          wrapper: spec.wrapper || el,
          content: spec.content || '#smooth-content',
          smooth: readNumber(spec.smooth, 1.2),
          effects: spec.effects !== false,
        });
        ownCleanup(() => {
          if (smoother && typeof smoother.kill === 'function') smoother.kill();
        });
        animationInstance = smoother;
        clearTimeout(failsafeTimer);
        return;
      }

      if (customName) {
        const factory = customEffects.get(customName);
        if (!factory) {
          warnOnce(
            `missing-effect:${customName}`,
            `Custom effect "${customName}" is not registered via FaststrapGsap.register().`,
          );
          revealElement(el);
          return;
        }
        const opts = parseJsonAttr(el.dataset.fsGsapOptions, {});
        const effectResult = factory(el, opts, currentCtx);
        if (typeof effectResult === 'function') ownCleanup(effectResult);
        else animationInstance = effectResult || null;
        return;
      }

      if (el.dataset.fsGsapQuickSetter && typeof gsap.quickSetter === 'function') {
        const spec = parseJsonAttr(el.dataset.fsGsapQuickSetter, { prop: 'x', unit: 'px' });
        const setter = gsap.quickSetter(el, spec.prop || 'x', spec.unit || 'px');
        animationInstance = setter;
        el._fsQuickSetter = setter;
        ownCleanup(() => {
          delete el._fsQuickSetter;
        });
        clearTimeout(failsafeTimer);
        return;
      }

      if (!el.dataset.fsGsap) {
        clearTimeout(failsafeTimer);
        return;
      }

      const preset = PRESETS[presetName] || PRESETS['fade-up'];
      const duration = readNumber(el.dataset.fsGsapDuration, 0.45);
      const vars = {
        ...preset,
        duration: simpleMobile ? Math.min(duration, 0.25) : duration,
        delay: readNumber(el.dataset.fsGsapDelay, 0),
        ease: el.dataset.fsGsapEase || 'power2.out',
        ...extraVars,
        onComplete: () => {
          clearTimeout(failsafeTimer);
          revealElement(el);
          emitEvent(el, 'fs:gsap:complete', { id: instanceId, preset: presetName });
        },
      };
      if (method === 'from' && vars.clearProps === undefined) {
        vars.clearProps = 'transform,opacity';
      }

      const stagger = simpleMobile ? 0 : parseStagger(el.dataset.fsGsapStagger);
      const animTarget = stagger && el.children.length > 0 ? el.children : el;
      const finalVars = stagger && el.children.length > 0 ? { ...vars, stagger } : vars;
      if (scrollSpec && !simpleMobile) {
        const st = resolveScrollConfig(el, scrollSpec);
        if (st) finalVars.scrollTrigger = st;
      }

      const runTween = () => {
        if (animationInstance && typeof animationInstance.kill === 'function') {
          animationInstance.kill();
        }
        if (method === 'fromTo') {
          const fromVars = { ...preset, ...extraVars };
          const endVars = { ...toVars };
          const tweenConfigKeys = ['duration', 'delay', 'ease', 'stagger', 'repeat', 'repeatDelay', 'yoyo', 'overwrite', 'immediateRender', 'onComplete', 'keyframes'];
          tweenConfigKeys.forEach((key) => {
            if (finalVars[key] !== undefined && endVars[key] === undefined) endVars[key] = finalVars[key];
            delete fromVars[key];
          });
          if (finalVars.scrollTrigger) endVars.scrollTrigger = finalVars.scrollTrigger;
          animationInstance = gsap.fromTo(animTarget, fromVars, endVars);
        } else if (typeof gsap[method] === 'function') {
          animationInstance = gsap[method](animTarget, finalVars);
        } else {
          animationInstance = gsap.from(animTarget, finalVars);
        }
        if (instanceId && animationInstance) namedInstances.set(instanceId, animationInstance);
        if (mountedRecord) mountedRecord.instance = animationInstance;
        if (finalVars.scrollTrigger) clearTimeout(failsafeTimer);
        if (activation) activation.instance = animationInstance;
        return animationInstance;
      };

      const triggerMode = el.dataset.fsGsapTrigger || 'load';
      if (triggerMode === 'hover') {
        clearTimeout(failsafeTimer);
        const onEnter = () => currentCtx.add(() => runTween());
        el.addEventListener('mouseenter', onEnter);
        ownCleanup(() => el.removeEventListener('mouseenter', onEnter));
      } else if (triggerMode === 'click') {
        clearTimeout(failsafeTimer);
        const onClick = () => currentCtx.add(() => runTween());
        el.addEventListener('click', onClick);
        ownCleanup(() => el.removeEventListener('click', onClick));
      } else if (triggerMode === 'focus') {
        clearTimeout(failsafeTimer);
        const onFocus = () => currentCtx.add(() => runTween());
        el.addEventListener('focus', onFocus);
        ownCleanup(() => el.removeEventListener('focus', onFocus));
      } else if (triggerMode === 'in-view' && typeof IntersectionObserver === 'function') {
        const io = new IntersectionObserver(
          (entries) => {
            if (entries.some((entry) => entry.isIntersecting)) {
              io.disconnect();
              currentCtx.add(() => runTween());
            }
          },
          { threshold: 0.1 },
        );
        io.observe(el);
        ownCleanup(() => io.disconnect());
      } else {
        runTween();
      }
    };

    let currentCtx = null;
    let mountedRecord = null;
    const runOwnedInMedia = (simpleMobile) => {
      const cleanupStart = ownedCleanups.length;
      const activation = { instance: null };
      activeMediaActivation = activation;
      runInMedia(simpleMobile);
      activation.instance = animationInstance;
      const mediaCleanups = ownedCleanups.slice(cleanupStart);
      const ownedInstance = activation.instance;
      if (instanceId && ownedInstance) namedInstances.set(instanceId, ownedInstance);
      if (mountedRecord) mountedRecord.instance = ownedInstance;
      return () => {
        mediaCleanups.splice(0).reverse().forEach((cleanup) => {
          try {
            cleanup();
          } catch (_err) {
            // Continue cleaning resources owned by this media activation.
          }
          const cleanupIndex = ownedCleanups.indexOf(cleanup);
          if (cleanupIndex !== -1) ownedCleanups.splice(cleanupIndex, 1);
        });
        if (instanceId && namedInstances.get(instanceId) === activation.instance) {
          namedInstances.delete(instanceId);
        }
        if (mountedRecord && mountedRecord.instance === activation.instance) {
          mountedRecord.instance = null;
        }
      };
    };
    try {
      const ctx = gsap.context((self) => {
        currentCtx = self;
        const mm = gsap.matchMedia();
        if (mobileMode === 'off') {
          mm.add('(prefers-reduced-motion: no-preference) and (min-width: 768px)', () => runOwnedInMedia(false));
          mm.add('(max-width: 767.98px)', () => {
            clearTimeout(failsafeTimer);
            revealElement(el);
          });
        } else if (mobileMode === 'simple') {
          mm.add('(prefers-reduced-motion: no-preference) and (min-width: 768px)', () => runOwnedInMedia(false));
          mm.add('(prefers-reduced-motion: no-preference) and (max-width: 767.98px)', () => runOwnedInMedia(true));
        } else {
          mm.add('(prefers-reduced-motion: no-preference)', () => runOwnedInMedia(false));
        }

        mm.add('(prefers-reduced-motion: reduce)', () => {
          clearTimeout(failsafeTimer);
          if (el.dataset.fsGsapText) {
            const spec = parseJsonAttr(el.dataset.fsGsapText, {});
            if (spec.text !== undefined) el.textContent = String(spec.text);
          }
          if (el.dataset.fsGsapScramble) {
            const spec = parseJsonAttr(el.dataset.fsGsapScramble, {});
            if (spec.text !== undefined) el.textContent = String(spec.text);
          }
          revealElement(el);
        });
      }, el);

      if (prefersReducedMotion()) {
        clearTimeout(failsafeTimer);
        revealElement(el);
      }

      const record = {
        ctx,
        id: instanceId,
        instance: animationInstance,
        failsafeTimer,
        cleanups: ownedCleanups,
      };
      mountedRecord = record;
      mounted.set(el, record);
      activeElements.add(el);
      if (instanceId && animationInstance) {
        namedInstances.set(instanceId, animationInstance);
      }

      emitEvent(el, 'fs:gsap:mount', { id: instanceId, preset: customName || (isTimeline ? 'timeline' : presetName) });
    } catch (err) {
      clearTimeout(failsafeTimer);
      delete el.dataset.fsGsapInit;
      revealElement(el);
      warnOnce(
        `mount-error:${err && err.message ? err.message : 'unknown'}`,
        `Animation mount failed safely: ${err && err.message ? err.message : err}`,
      );
    }
  };

  const init = (root = document) => {
    const targets = collectTargets(root);
    targets.forEach(mountElement);
    mountControls(root);
    mountScrollTo(root);
  };

  const destroyElement = (el) => {
    const record = mounted.get(el);
    if (!record) return;

    clearTimeout(record.failsafeTimer);
    (record.cleanups || []).splice(0).reverse().forEach((cleanup) => {
      try {
        cleanup();
      } catch (_err) {
        // Continue tearing down the remaining owned resources.
      }
    });
    try {
      if (record.ctx && typeof record.ctx.revert === 'function') {
        record.ctx.revert();
      }
    } catch (_err) {
      // Never throw during teardown
    }

    if (record.id && namedInstances.get(record.id) === record.instance) {
      namedInstances.delete(record.id);
    }

    mounted.delete(el);
    activeElements.delete(el);
    delete el.dataset.fsGsapInit;
    revealElement(el);
    emitEvent(el, 'fs:gsap:destroy', { id: record.id });
  };

  const destroy = (root = document) => {
    const interactive = collectInteractive(root);
    interactive.forEach((el) => {
      const records = interactiveBindings.get(el);
      if (!records) return;
      records.forEach((record) => {
        el.removeEventListener(record.event || 'click', record.handler);
        if (record.animation && typeof record.animation.kill === 'function') record.animation.kill();
      });
      interactiveBindings.delete(el);
      delete el.dataset.fsGsapControlInit;
      delete el.dataset.fsGsapScrollToInit;
    });
    if (!root || root === document) {
      Array.from(activeElements).forEach(destroyElement);
      return;
    }

    const targets = collectTargets(root);
    targets.forEach(destroyElement);

    // Also prune any detached elements no longer in document.body
    activeElements.forEach((el) => {
      if (!document.body || !document.body.contains(el)) {
        destroyElement(el);
      }
    });
  };

  const refresh = () => {
    if (refreshRaf !== null) return;
    const run = () => {
      refreshRaf = null;
      if (window.ScrollTrigger && typeof window.ScrollTrigger.refresh === 'function') {
        window.ScrollTrigger.refresh();
      }
    };
    if (typeof requestAnimationFrame === 'function') {
      refreshRaf = requestAnimationFrame(run);
    } else {
      run();
    }
  };

  const register = (name, factory) => {
    if (typeof name !== 'string' || !name.trim() || typeof factory !== 'function') {
      throw new TypeError('FaststrapGsap.register(name, factory) requires a name string and function.');
    }
    customEffects.set(name.trim(), factory);
  };

  const get = (id) => namedInstances.get(id) || null;

  // ── HTMX 2 / HTMX 4 & History Lifecycle ────────────────────────────────

  const isAppendSwap = (event) => {
    const swapStyle =
      event?.detail?.swapSpec?.swapStyle ||
      event?.detail?.ctx?.swapStyle ||
      event?.detail?.target?.getAttribute?.('hx-swap') ||
      '';
    const primaryStyle = String(swapStyle).trim().split(/\s+/)[0];
    return ['beforeend', 'afterbegin', 'beforebegin', 'afterend'].includes(primaryStyle);
  };

  const shouldDestroySwapTarget = (event) =>
    event?.detail?.shouldSwap !== false && !isAppendSwap(event);

  const bindLifecycle = () => {
    if (booted) return;
    booted = true;

    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', () => init(document));
    } else {
      init(document);
    }

    const onSwap = (event, elt) => {
      init(elt || document);
      refresh();
    };

    if (window.FaststrapHtmx) {
      window.FaststrapHtmx.onSwap(onSwap);
      window.FaststrapHtmx.on('htmx:beforeSwap', (event) => {
        if (!shouldDestroySwapTarget(event)) return;
        const target = window.FaststrapHtmx.swap(event);
        if (target) destroy(target);
      });
    } else {
      document.addEventListener('htmx:afterSwap', (e) => onSwap(e, e.detail?.elt || e.target));
      document.addEventListener('htmx:after:swap', (e) =>
        onSwap(e, e.detail?.ctx?.target || e.target),
      );
      document.addEventListener('htmx:beforeSwap', (e) => {
        if (!shouldDestroySwapTarget(e)) return;
        const target = e.detail?.elt || e.target;
        if (target) destroy(target);
      });
      document.addEventListener('htmx:before:swap', (e) => {
        if (!shouldDestroySwapTarget(e)) return;
        const target = e.detail?.ctx?.target || e.target;
        if (target) destroy(target);
      });
    }

    // Out-of-band swaps
    document.addEventListener('htmx:oobAfterSwap', (e) => {
      init(e.detail?.target || e.target || document);
      refresh();
    });

    // Clean internal mount markers on HTMX 2's history snapshot without
    // destroying/replaying animations on the still-visible live page.
    document.addEventListener('htmx:beforeHistorySave', (event) => {
      const historyElt = event.detail?.historyElt;
      if (!historyElt) return;
      const marked = [];
      if (historyElt.matches?.('[data-fs-gsap-init], [data-fs-gsap-control-init], [data-fs-gsap-scroll-to-init]')) {
        marked.push(historyElt);
      }
      historyElt.querySelectorAll?.(
        '[data-fs-gsap-init], [data-fs-gsap-control-init], [data-fs-gsap-scroll-to-init]',
      ).forEach((el) => marked.push(el));
      const savedMarkers = marked.map((el) => ({
        el,
        gsap: el.dataset.fsGsapInit,
        control: el.dataset.fsGsapControlInit,
        scrollTo: el.dataset.fsGsapScrollToInit,
      }));
      savedMarkers.forEach(({ el }) => {
        delete el.dataset.fsGsapInit;
        delete el.dataset.fsGsapControlInit;
        delete el.dataset.fsGsapScrollToInit;
      });
      window.setTimeout(() => {
        savedMarkers.forEach(({ el, gsap, control, scrollTo }) => {
          if (!el.isConnected) return;
          if (gsap !== undefined) el.dataset.fsGsapInit = gsap;
          if (control !== undefined) el.dataset.fsGsapControlInit = control;
          if (scrollTo !== undefined) el.dataset.fsGsapScrollToInit = scrollTo;
        });
      }, 0);
    });
    document.addEventListener('htmx:historyRestore', () => init(document));
    window.addEventListener('pageshow', (e) => {
      if (e.persisted) init(document);
    });

    // Refresh scroll positions once fonts or images finish loading
    if (document.fonts && document.fonts.ready && typeof document.fonts.ready.then === 'function') {
      document.fonts.ready.then(() => refresh());
    }
    window.addEventListener('load', () => refresh(), { once: true });
  };

  const flipCapture = (root = document) => {
    if (!window.Flip || typeof window.Flip.getState !== 'function') return;
    const scope = root && typeof root.querySelectorAll === 'function' ? root : document;
    const containers = [];
    if (scope !== document && typeof scope.matches === 'function' && scope.matches('[data-fs-gsap-flip]')) {
      containers.push(scope);
    }
    scope.querySelectorAll('[data-fs-gsap-flip]').forEach((el) => containers.push(el));
    containers.forEach((el) => {
      const spec = parseJsonAttr(el.dataset.fsGsapFlip, {});
      const rawSel = (spec.targets || ':scope > *').trim();
      const scopedSel = rawSel.startsWith('>') ? `:scope ${rawSel}` : rawSel;
      const targets = el.querySelectorAll(scopedSel);
      if (targets.length > 0) {
        pendingFlipStates.set(el, window.Flip.getState(targets));
      }
    });
  };

  window.FaststrapGsap = {
    init,
    destroy,
    refresh,
    register,
    get,
    flipCapture,
    utils: () => (typeof window !== 'undefined' && window.gsap ? window.gsap.utils : null),
    defaults: (vars) => (typeof window !== 'undefined' && window.gsap ? window.gsap.defaults(vars) : null),
  };

  bindLifecycle();
})();
