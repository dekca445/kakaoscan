(() => {
  const state = __STATE__;
  const previous = window.__kakaoMotion;
  const changedRoute = Boolean(previous && previous.route !== state.route);
  const entries = (previous?.entries || 0) + (changedRoute ? 1 : 0);
  const phases = (previous?.phases || []).slice(-12);
  previous?.dispose();

  const preference = window.matchMedia('(prefers-reduced-motion: reduce)');
  const host = document.querySelector('[data-testid="stMain"]') || window;
  const content = document.querySelector('.st-key-page_content');
  const routes = ['Beranda', 'Deteksi Buah', 'Edukasi Kakao', 'Riwayat Deteksi', 'Evaluasi Model', 'Tentang Kami'];
  const tracked = new Set(), counted = new Set(), frames = new Set(), timers = new Set();
  const videos = new Map(), finalValues = new Map(), busy = new Set(), pressed = new Set(), animations = new Set();
  let disposed = false, scanFrame = 0, scrollFrame = 0, focused = false, predictionPending = false;
  const feedback = document.createElement('div');
  feedback.className = 'navigation-feedback';
  feedback.setAttribute('role', 'status');
  feedback.setAttribute('aria-live', 'polite');
  document.body.append(feedback);

  // A bounded DOM trace lets QA inspect real interaction phases after fast reruns.
  const phase = (name, details = {}) => {
    phases.push({phase: name, at: Date.now(), ...details});
    if (phases.length > 16) phases.shift();
    document.querySelector('.motion-controller-marker')?.setAttribute('data-interaction-phases', JSON.stringify(phases));
  };

  const request = fn => {
    const id = requestAnimationFrame(time => { frames.delete(id); if (!disposed) fn(time); });
    frames.add(id); return id;
  };
  const later = (fn, delay) => {
    const id = setTimeout(() => { timers.delete(id); if (!disposed) fn(); }, delay);
    timers.add(id); return id;
  };
  const announce = text => { feedback.textContent = text; feedback.classList.add('is-visible'); };
  const visible = node => { node.classList.remove('is-pending'); node.classList.add('is-visible'); };
  const clearBusy = () => {
    busy.forEach(button => { button.classList.remove('is-busy'); button.removeAttribute('aria-busy'); button.removeAttribute('data-pending'); });
    busy.clear();
    pressed.forEach(button => { button.classList.remove('is-activated'); button.removeAttribute('data-pressed'); });
    pressed.clear();
    content?.removeAttribute('data-route-pending');
    feedback.classList.remove('is-visible');
  };
  const restore = () => {
    tracked.forEach(visible);
    finalValues.forEach((text, node) => { node.textContent = text; });
    document.querySelectorAll('.parallax-image').forEach(img => img.style.removeProperty('--parallax-offset'));
    clearBusy();
  };
  const count = node => {
    if (counted.has(node) || node.dataset.counted === 'true') return;
    counted.add(node); node.dataset.counted = 'true';
    const target = Number(node.dataset.countup), decimals = Number(node.dataset.decimals || 0);
    const finalText = node.textContent, suffix = node.dataset.suffix || '';
    if (!Number.isFinite(target) || preference.matches) return;
    finalValues.set(node, finalText); node.setAttribute('aria-label', finalText);
    const format = new Intl.NumberFormat('id-ID', {minimumFractionDigits: decimals, maximumFractionDigits: decimals});
    let start;
    const step = time => {
      if (!node.isConnected || preference.matches) { node.textContent = finalText; return; }
      if (start === undefined) start = time;
      const progress = Math.min(1, (time - start) / 650);
      node.textContent = format.format(target * (1 - Math.pow(1-progress, 3))) + suffix;
      if (progress < 1) request(step); else node.textContent = finalText;
    };
    request(step);
  };
  const reveal = node => { visible(node); node.querySelectorAll('[data-countup]').forEach(count); };
  const observer = 'IntersectionObserver' in window ? new IntersectionObserver(items => {
    items.forEach(item => { if (item.isIntersecting) { reveal(item.target); observer.unobserve(item.target); } });
  }, {threshold: .04, rootMargin: '0px 0px 160px 0px'}) : null;

  const hideVideo = video => { video.classList.remove('is-ready'); };
  const showVideo = video => {
    const record = videos.get(video);
    if (!record || preference.matches || video.paused || video.readyState < 2 || video.error) return;
    const show = () => { if (!disposed && video.isConnected && !preference.matches && !video.paused && !video.error) video.classList.add('is-ready'); };
    if (typeof video.requestVideoFrameCallback === 'function') {
      if (record.frame !== null) video.cancelVideoFrameCallback(record.frame);
      record.frame = video.requestVideoFrameCallback(() => { record.frame = null; show(); });
    } else show();
  };
  const syncVideo = video => {
    video.muted = true;
    if (preference.matches) { hideVideo(video); video.pause(); video.preload = 'none'; return; }
    video.preload = 'auto';
    if (video.error) { hideVideo(video); return; }
    const playback = video.play();
    if (playback) playback.then(() => showVideo(video)).catch(() => hideVideo(video));
  };
  const bindVideo = video => {
    const record = {frame: null, sources: new Map(), failed: new Set(), handlers: {
      playing: () => showVideo(video),
      waiting: () => hideVideo(video),
      stalled: () => hideVideo(video),
      canplay: () => showVideo(video),
      error: () => { hideVideo(video); video.pause(); }
    }};
    videos.set(video, record);
    Object.entries(record.handlers).forEach(([name, fn]) => video.addEventListener(name, fn));
    const sources = [...video.querySelectorAll('source')].filter(source => !source.media || window.matchMedia(source.media).matches);
    sources.forEach(source => {
      const fail = () => {
        record.failed.add(source); hideVideo(video);
        if (record.failed.size === sources.length) video.pause();
      };
      record.sources.set(source, fail); source.addEventListener('error', fail);
    });
    syncVideo(video);
  };
  const unbindVideo = (video, record) => {
    Object.entries(record.handlers).forEach(([name, fn]) => video.removeEventListener(name, fn));
    record.sources.forEach((fn, source) => source.removeEventListener('error', fn));
    if (record.frame !== null) video.cancelVideoFrameCallback?.(record.frame);
    if (!video.isConnected) video.pause();
  };

  const semantics = () => {
    // Streamlit can reuse containers across pages; remove labels from their old role.
    [['Menu utama', '.st-key-navigation'], ['Menu ponsel', '.st-key-mobile_menu_items'], ['Pilih kondisi buah', '.st-key-education_picker']].forEach(([label, selector]) => {
      document.querySelectorAll(`[aria-label="${label}"]`).forEach(node => {
        if (!node.matches(selector)) { node.removeAttribute('role'); node.removeAttribute('aria-label'); }
      });
    });
    document.querySelectorAll('button[aria-pressed]').forEach(button => {
      if (!button.closest('.st-key-education_picker')) button.removeAttribute('aria-pressed');
    });
    document.querySelectorAll('.st-key-navigation').forEach(nav => { nav.setAttribute('role', 'navigation'); nav.setAttribute('aria-label', 'Menu utama'); });
    document.querySelectorAll('.st-key-navigation button, .st-key-site_footer button, .st-key-mobile_menu_items button').forEach(button => {
      const current = button.textContent.trim() === state.route;
      if (current) button.setAttribute('aria-current', 'page'); else button.removeAttribute('aria-current');
    });
    const footer = document.querySelector('.st-key-site_footer');
    footer?.setAttribute('role', 'contentinfo');
    const picker = document.querySelector('.st-key-upload_panel [data-testid="stFileUploaderDropzone"] button');
    picker?.setAttribute('aria-label', 'Pilih foto');
    picker?.setAttribute('aria-describedby', 'upload-instructions upload-formats');
    const menu = document.querySelector('[class*="st-key-mobile_menu_"] button');
    menu?.setAttribute('aria-label', 'Menu navigasi');
    const mobile = document.querySelector('.st-key-mobile_menu_items');
    mobile?.setAttribute('role', 'navigation'); mobile?.setAttribute('aria-label', 'Menu ponsel');
    const condition = document.getElementById('condition-detail')?.getAttribute('data-condition');
    document.querySelectorAll('.st-key-education_picker button').forEach(button => {
      button.setAttribute('aria-pressed', String(Boolean(condition && button.closest('.st-key-learn_'+condition))));
    });
    const choices = document.querySelector('.st-key-education_picker');
    choices?.setAttribute('role', 'group'); choices?.setAttribute('aria-label', 'Pilih kondisi buah');
    document.querySelector('.st-key-history_search input')?.setAttribute('aria-describedby', 'history-search-help');
  };
  const attention = () => {
    if (focused || !state.focusTarget) return;
    const target = document.getElementById(state.focusTarget);
    if (!target) return;
    focused = true;
    request(() => {
      target.focus({preventScroll: true});
      target.scrollIntoView({block: 'start', behavior: preference.matches ? 'instant' : 'smooth'});
      content?.setAttribute('data-focus-target', state.focusTarget);
    });
  };
  const discover = () => {
    scanFrame = 0;
    if (disposed) return;
    try {
      document.querySelectorAll('.reveal').forEach(node => {
        if (tracked.has(node)) return;
        tracked.add(node);
        if (preference.matches || !observer || node.classList.contains('is-visible')) { reveal(node); return; }
        if (node.getBoundingClientRect().top >= innerHeight + 140) node.classList.add('is-pending'); else reveal(node);
        observer.observe(node);
      });
      tracked.forEach(node => { if (!node.isConnected) { observer?.unobserve(node); tracked.delete(node); counted.delete(node); finalValues.delete(node); } });
      document.querySelectorAll('.hero-video').forEach(video => { if (!videos.has(video)) bindVideo(video); });
      videos.forEach((record, video) => { if (!video.isConnected) { unbindVideo(video, record); videos.delete(video); } });
      semantics(); attention();
      document.querySelector('.motion-controller-marker')?.setAttribute('data-motion-status', 'ready');
    } catch (_) { restore(); }
  };
  const parallax = () => {
    scrollFrame = 0;
    if (preference.matches || innerWidth < 950) return;
    document.querySelectorAll('.parallax-image').forEach(img => {
      const box = img.parentElement.getBoundingClientRect();
      if (box.bottom < 0 || box.top > innerHeight) return;
      const offset = Math.max(-12, Math.min(12, (innerHeight/2-box.top-box.height/2)/innerHeight*22));
      img.style.setProperty('--parallax-offset', `${offset.toFixed(2)}px`);
    });
  };
  const onScroll = () => { if (!scrollFrame) scrollFrame = request(parallax); };
  const routeFor = button => {
    const label = button.textContent.trim();
    if (button.closest('.st-key-navigation, .st-key-site_footer, .st-key-mobile_menu_items') && routes.includes(label)) return label;
    if (button.closest('.st-key-desktop_brand, .st-key-mobile_brand')) return 'Beranda';
    if (button.closest('.st-key-hero_start, .st-key-home_cta_start, .st-key-history_start')) return 'Deteksi Buah';
    if (button.closest('.st-key-hero_education, [class*="st-key-home_condition_"]')) return 'Edukasi Kakao';
    if (button.closest('.st-key-intro_technology')) return 'Evaluasi Model';
    return null;
  };
  const pendingRoute = (route, button) => {
    if (!route || route === state.route) return;
    content?.setAttribute('data-route-pending', route);
    announce(`Membuka ${route}…`);
    phase('pending', {route, current: state.route});
    if (button) { busy.add(button); button.classList.add('is-busy'); button.setAttribute('aria-busy', 'true'); button.setAttribute('data-pending', 'true'); }
  };
  const activate = button => {
    pressed.add(button); button.classList.add('is-activated');
    later(() => { button.classList.remove('is-activated'); pressed.delete(button); }, 320);
  };
  const onClick = event => {
    const button = event.target.closest?.('button');
    if (!button || button.disabled) return;
    if (busy.has(button) || (predictionPending && button.closest('.st-key-run_prediction'))) { event.preventDefault(); event.stopImmediatePropagation(); return; }
    activate(button);
    phase('accepted', {button: button.textContent.trim(), latencyMs: typeof performance !== 'undefined' && event.timeStamp ? Math.round(performance.now()-event.timeStamp) : null});
    const route = routeFor(button);
    if (route) pendingRoute(route, button);
    if (route && button.closest('.st-key-mobile_menu_items')) {
      // Let Streamlit receive the route click, then close its native popover.
      later(() => {
        if (document.querySelector('.st-key-mobile_menu_items')) {
          document.querySelector('.st-key-mobile_menu_trigger button')?.click();
        }
      }, 0);
    }
    if (button.closest('.st-key-run_prediction')) {
      predictionPending = true;
      busy.add(button); button.classList.add('is-busy'); button.setAttribute('aria-busy', 'true');
      announce('Menganalisis foto…');
    }
  };
  const onPointerDown = event => {
    const button = event.target.closest?.('button');
    if (button && !button.disabled) { pressed.add(button); button.setAttribute('data-pressed', 'true'); }
  };
  const release = () => { pressed.forEach(button => button.removeAttribute('data-pressed')); };
  const onKeyDown = event => {
    if (event.key !== 'Enter' && event.key !== ' ') return;
    const button = event.target.closest?.('button');
    if (button && !button.disabled) { pressed.add(button); button.setAttribute('data-pressed', 'true'); }
  };
  const onPreference = () => {
    if (preference.matches) { restore(); animations.forEach(animation => animation.cancel()); }
    videos.forEach((_, video) => syncVideo(video)); onScroll();
  };
  const mutations = new MutationObserver(() => { if (!scanFrame) scanFrame = request(discover); });
  window.__kakaoMotion = {
    route: state.route, entries, phases,
    dispose() {
      disposed = true; observer?.disconnect(); mutations.disconnect();
      frames.forEach(cancelAnimationFrame); frames.clear(); timers.forEach(clearTimeout); timers.clear();
      animations.forEach(animation => animation.cancel()); animations.clear();
      host.removeEventListener('scroll', onScroll); window.removeEventListener('resize', onScroll);
      document.removeEventListener('click', onClick, true); document.removeEventListener('pointerdown', onPointerDown, true);
      document.removeEventListener('pointerup', release, true); document.removeEventListener('keydown', onKeyDown, true); document.removeEventListener('keyup', release, true);
      window.removeEventListener('error', restore); preference.removeEventListener('change', onPreference);
      videos.forEach((record, video) => unbindVideo(video, record));
      restore(); feedback.remove(); tracked.clear(); counted.clear(); videos.clear(); finalValues.clear();
    }
  };
  try {
    content?.removeAttribute('data-route-pending');
    content?.setAttribute('data-current-route', state.route);
    content?.setAttribute('data-route-entries', String(entries));
    content?.setAttribute('data-render-id', String(state.renderId));
    if (!state.focusTarget) content?.removeAttribute('data-focus-target');
    if (changedRoute) {
      host.scrollTo({top: 0, behavior: 'instant'});
      if (!preference.matches && content?.animate) {
        const started = Date.now();
        const animation = content.animate([{opacity: .5, transform: 'translateY(6px)'}, {opacity: 1, transform: 'none'}], {duration: 220, easing: 'cubic-bezier(.2,.7,.2,1)'});
        animations.add(animation); animation.onfinish = () => { animations.delete(animation); phase('entered', {route: state.route, elapsedMs: Date.now()-started}); };
      }
    }
    discover(); onScroll(); phase('ready', {route: state.route, entries, reducedMotion: preference.matches});
    // Native popovers are portals outside the app container.
    mutations.observe(document.body, {childList: true, subtree: true});
    host.addEventListener('scroll', onScroll, {passive: true}); window.addEventListener('resize', onScroll, {passive: true});
    document.addEventListener('click', onClick, true); document.addEventListener('pointerdown', onPointerDown, true);
    document.addEventListener('pointerup', release, true); document.addEventListener('keydown', onKeyDown, true); document.addEventListener('keyup', release, true);
    window.addEventListener('error', restore); preference.addEventListener('change', onPreference);
  } catch (_) { window.__kakaoMotion.dispose(); }
})();
