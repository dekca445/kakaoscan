/* Isolated DOM fixtures; never changes browser, network, or OS preferences. */
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
const source = fs.readFileSync(path.join(root, 'components/motion.js'), 'utf8');

class Element {
  constructor(text = '', zone = '') {
    this.textContent = text; this.zone = zone; this.dataset = {}; this.attributes = new Map(); this.handlers = new Map();
    this.classes = new Set(); this.isConnected = true; this.style = {setProperty() {}, removeProperty() {}};
    this.classList = {add: (...names) => names.forEach(name => this.classes.add(name)), remove: (...names) => names.forEach(name => this.classes.delete(name)), contains: name => this.classes.has(name)};
  }
  setAttribute(name, value) { this.attributes.set(name, value); }
  getAttribute(name) { return this.attributes.get(name) ?? null; }
  removeAttribute(name) { this.attributes.delete(name); }
  addEventListener(name, fn) { if (!this.handlers.has(name)) this.handlers.set(name, new Set()); this.handlers.get(name).add(fn); }
  removeEventListener(name, fn) { this.handlers.get(name)?.delete(fn); }
  emit(name, event = {}) { this.handlers.get(name)?.forEach(fn => fn(event)); }
  count() { return [...this.handlers.values()].reduce((n, set) => n + set.size, 0); }
  append(child) { child.parent = this; }
  remove() { this.isConnected = false; }
  querySelectorAll() { return []; }
  getBoundingClientRect() { return {top: 1300}; }
  closest(selector) {
    if (selector === 'button' && this.zone !== 'option') return this;
    if (this.zone === 'nav' && selector.includes('.st-key-navigation')) return this;
    if (this.zone === 'mobile' && selector.includes('.st-key-mobile_menu_items')) return this;
    if (this.zone === 'predict' && selector.includes('.st-key-run_prediction')) return this;
    if (this.zone === 'option' && selector.includes('[role="option"]')) return this;
    return null;
  }
}
function fixture({reduced = false, intersection = true} = {}) {
  const preference = new Element(); preference.matches = reduced;
  const host = new Element(); host.scrolls = 0; host.scrollTo = () => host.scrolls++;
  const window = new Element(); window.matchMedia = () => preference;
  const content = new Element(); content.animations = []; content.animate = (frames, options) => { const animation = {frames, options, cancelled: false, cancel() { this.cancelled = true; }}; content.animations.push(animation); return animation; };
  const marker = new Element(), stat = new Element('95,69%'), reveal = new Element();
  stat.dataset = {countup: '95.69', decimals: '2', suffix: '%'};
  reveal.querySelectorAll = () => [stat];
  const nav = new Element(), homeButton = new Element('Beranda', 'nav'), targetButton = new Element('Deteksi Buah', 'nav'), predictButton = new Element('Periksa Buah', 'predict'), mobileButton = new Element('Edukasi Kakao', 'mobile');
  const detail = new Element(); detail.focuses = 0; detail.scrolls = 0; detail.focus = () => detail.focuses++; detail.scrollIntoView = () => detail.scrolls++;
  const video = new Element(); Object.assign(video, {readyState: 0, error: null, paused: true, plays: 0, pauses: 0, videoFrames: new Map(), nextFrame: 0,
    play() { this.plays++; this.paused = false; return Promise.resolve(); }, pause() { this.pauses++; this.paused = true; },
    requestVideoFrameCallback(fn) { const id = ++this.nextFrame; this.videoFrames.set(id, fn); return id; },
    cancelVideoFrameCallback(id) { this.videoFrames.delete(id); },
    paint() { const callbacks = [...this.videoFrames.values()]; this.videoFrames.clear(); callbacks.forEach(fn => fn()); }
  });
  const mediaSource = new Element(); video.querySelectorAll = () => [mediaSource];
  const observers = [];
  class Observer { constructor(fn) { this.callback = fn; this.disconnected = false; observers.push(this); } observe() {} unobserve() {} disconnect() { this.disconnected = true; } }
  if (intersection) window.IntersectionObserver = Observer;
  const document = new Element(); document.body = new Element(); document.createElement = () => new Element();
  document.getElementById = id => id === 'condition-detail' || id === 'analysis-result' ? detail : null;
  document.querySelector = selector => selector.includes('stMain') ? host : selector === '.st-key-page_content' ? content : selector === '.motion-controller-marker' ? marker : null;
  document.querySelectorAll = selector => selector === '.reveal' ? [reveal] : selector === '.hero-video' ? [video] : selector === '.st-key-navigation' ? [nav] : selector.includes('.st-key-navigation button') ? [homeButton, targetButton] : [];
  let nextFrame = 0, nextTimer = 0;
  const frames = new Map(), timers = new Map();
  const context = vm.createContext({window, document, innerWidth: 1366, innerHeight: 768, Intl, IntersectionObserver: Observer, MutationObserver: Observer,
    requestAnimationFrame(fn) { const id = ++nextFrame; frames.set(id, fn); return id; }, cancelAnimationFrame(id) { frames.delete(id); },
    setTimeout(fn) { const id = ++nextTimer; timers.set(id, fn); return id; }, clearTimeout(id) { timers.delete(id); }
  });
  const run = (route, focusTarget = null) => vm.runInContext(source.replace('__STATE__', JSON.stringify({route, renderId: nextFrame + 1, focusTarget})), context);
  const flush = time => { const callbacks = [...frames.values()]; frames.clear(); callbacks.forEach(fn => fn(time)); };
  const click = button => { const event = {target: button, blocked: false, preventDefault() { this.blocked = true; }, stopImmediatePropagation() { this.blocked = true; }}; document.emit('click', event); return event; };
  return {window, document, preference, host, content, marker, stat, reveal, video, mediaSource, observers, frames, timers, homeButton, targetButton, predictButton, mobileButton, detail, run, flush, click};
}

(async () => {
  const normal = fixture(); normal.run('Beranda'); await Promise.resolve();
  assert.equal(normal.marker.getAttribute('data-motion-status'), 'ready');
  assert(normal.reveal.classList.contains('is-pending'));
  assert.equal(normal.homeButton.getAttribute('aria-current'), 'page');
  assert.equal(normal.video.plays, 1);
  assert(!normal.video.classList.contains('is-ready'), 'poster must remain before a playable frame');
  normal.video.readyState = 4; normal.video.emit('playing'); normal.video.paint();
  assert(normal.video.classList.contains('is-ready'));
  normal.video.emit('waiting'); assert(!normal.video.classList.contains('is-ready'));
  normal.video.emit('playing'); normal.video.paint(); assert(normal.video.classList.contains('is-ready'));

  normal.click(normal.targetButton);
  assert.equal(normal.content.getAttribute('data-route-pending'), 'Deteksi Buah');
  assert.equal(normal.targetButton.getAttribute('aria-busy'), 'true');
  normal.run('Deteksi Buah');
  assert(normal.observers.slice(0, 2).every(observer => observer.disconnected));
  assert.equal(normal.host.scrolls, 1);
  assert.equal(normal.content.animations.length, 1);
  assert.equal(normal.content.animations[0].options.duration, 220);
  normal.run('Deteksi Buah');
  assert.equal(normal.content.animations.length, 1, 'same-route reruns must not animate route entrance');
  assert.equal(normal.targetButton.getAttribute('aria-busy'), null);
  assert.equal(normal.targetButton.getAttribute('aria-current'), 'page');

  assert.equal(normal.click(normal.predictButton).blocked, false);
  assert.equal(normal.click(normal.predictButton).blocked, true, 'a second activation must not reach the widget while busy');
  assert.equal(normal.click(new Element('Periksa Buah', 'predict')).blocked, true, 'replacement DOM during rerun must not accept another inference');
  normal.run('Deteksi Buah', 'analysis-result'); normal.flush(0);
  assert.equal(normal.detail.focuses, 1); assert.equal(normal.detail.scrolls, 1);
  assert.equal(normal.predictButton.getAttribute('aria-busy'), null);
  normal.document.emit('keydown', {key: ' ', target: normal.targetButton});
  assert.equal(normal.targetButton.getAttribute('data-pressed'), 'true');
  normal.document.emit('keyup'); assert.equal(normal.targetButton.getAttribute('data-pressed'), null);
  assert.equal(normal.window.count(), 2); assert.equal(normal.host.count(), 1); assert.equal(normal.preference.count(), 1); assert.equal(normal.document.count(), 5); assert.equal(normal.video.count(), 5);
  normal.preference.matches = true; normal.preference.emit('change');
  assert(normal.video.paused); assert(!normal.video.classList.contains('is-ready'));
  assert(!normal.reveal.classList.contains('is-pending'));
  assert.equal(normal.stat.textContent, '95,69%');
  normal.window.__kakaoMotion.dispose();
  assert.equal(normal.window.count() + normal.host.count() + normal.preference.count() + normal.document.count() + normal.video.count(), 0);
  assert.equal(normal.frames.size + normal.timers.size + normal.video.videoFrames.size, 0);
  assert.equal(normal.mediaSource.count(), 0);

  const reduced = fixture({reduced: true}); reduced.run('Beranda');
  assert.equal(reduced.video.plays, 0); assert(reduced.video.paused); assert.equal(reduced.video.preload, 'none');
  reduced.run('Edukasi Kakao', 'condition-detail'); reduced.flush(0);
  assert.equal(reduced.content.animations.length, 0); assert.equal(reduced.detail.focuses, 1);
  reduced.window.__kakaoMotion.dispose();

  const fallback = fixture({intersection: false}); fallback.run('Beranda');
  assert(!fallback.reveal.classList.contains('is-pending'));
  fallback.flush(0); fallback.flush(700); assert.equal(fallback.stat.textContent, '95,69%');
  fallback.video.error = {code: 4}; fallback.video.emit('error');
  assert(!fallback.video.classList.contains('is-ready')); assert(fallback.video.paused);
  fallback.window.emit('error'); assert(!fallback.reveal.classList.contains('is-pending'));
  fallback.window.__kakaoMotion.dispose();
  const missing = fixture(); missing.run('Beranda'); missing.mediaSource.emit('error');
  assert(missing.video.paused); assert(!missing.video.classList.contains('is-ready'));
  missing.window.__kakaoMotion.dispose(); assert.equal(missing.mediaSource.count(), 0);
  const mobile = fixture(); mobile.run('Beranda'); mobile.click(mobile.mobileButton);
  assert.equal(mobile.content.getAttribute('data-route-pending'), 'Edukasi Kakao');
  mobile.run('Edukasi Kakao', 'condition-detail'); mobile.flush(0);
  assert.equal(mobile.detail.focuses, 1); mobile.window.__kakaoMotion.dispose();
  const report = {passed: true, scope: 'Isolated fixtures, not browser/network emulation', checks: ['single disposable controller', 'observer and listener cleanup', 'timer/frame cleanup', 'semantic current navigation', 'immediate pending route feedback', '220ms entrance only on route changes', 'busy state cleared on completion', 'duplicate activation blocked while busy', 'one-shot detail/result focus', 'poster before first playable frame', 'buffering/error returns to poster', 'reduced-motion prevents playback and route animation', 'final statistic restored', 'visible fallback after enhancement failure']};
  const output = path.join(root, 'artifacts/qa_usability_03/motion_validation.json');
  fs.mkdirSync(path.dirname(output), {recursive: true});
  fs.writeFileSync(output, JSON.stringify(report, null, 2));
  console.log(JSON.stringify(report));
})().catch(error => { console.error(error); process.exitCode = 1; });
