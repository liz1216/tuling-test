const form = document.getElementById('unlock-form');
const password = document.getElementById('password');
const button = document.getElementById('unlock');
const status = document.getElementById('status');
const gate = document.getElementById('gate');
const unlocked = document.getElementById('unlocked');
const pageMenu = document.getElementById('page-menu');
const content = document.getElementById('content');
const runtimeStatus = document.getElementById('runtime-status');
const lock = document.getElementById('lock');
const credentialInputs = [...document.querySelectorAll('[data-credential]')];

const ITERATIONS = 600000;
const CREDENTIAL_NAMES = Object.freeze(['DEEPSEEK_API_KEY', 'XF_APPID', 'XF_APIKEY', 'XF_APISECRET']);
const baseURL = new URL('.', location.href);
const basePath = baseURL.pathname.endsWith('/') ? baseURL.pathname : `${baseURL.pathname}/`;
const encoder = new TextEncoder();
const decoder = new TextDecoder('utf-8', {fatal: true});

let generation = 0;
let renderGeneration = 0;
let controller = null;
let key = null;
let app = null;
let credentials = Object.create(null);
let frame = null;
let currentPage = null;
let assetLookup = new Map();
const assetURLs = new Map();
const assetRequests = new Map();

function decodeBase64(value, label) {
  if (typeof value !== 'string' || !/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(value)) {
    throw new Error(`${label}无效`);
  }
  try {
    const binary = atob(value);
    return Uint8Array.from(binary, character => character.charCodeAt(0));
  } catch {
    throw new Error(`${label}无效`);
  }
}

function canonicalPath(value) {
  let decoded;
  try { decoded = decodeURIComponent(String(value)).replaceAll('\\', '/'); }
  catch { throw new Error('资源路径无效'); }
  if (decoded.includes('\0')) throw new Error('资源路径无效');
  const parts = [];
  for (const part of decoded.split('/')) {
    if (!part || part === '.') continue;
    if (part === '..') {
      if (!parts.length) throw new Error('资源路径越界');
      parts.pop();
    } else parts.push(part);
  }
  return parts.join('/');
}

function assetType(path, type) {
  if (type !== 'application/octet-stream') return type;
  if (/\.(?:c?m?js)$/i.test(path)) return 'text/javascript';
  if (/\.css$/i.test(path)) return 'text/css';
  if (/\.json$/i.test(path)) return 'application/json';
  if (/\.svg$/i.test(path)) return 'image/svg+xml';
  return type;
}

function isCurrent(session) {
  return session === generation && key && app;
}

function message(error, fallback = '加载失败，请刷新重试') {
  return error instanceof Error && error.message ? error.message : fallback;
}

function validateApp(value) {
  if (!value || value.format !== 'tuling-encrypted' || value.version !== 1) throw new Error('页面版本异常，请刷新');
  if (!value.pages || typeof value.pages !== 'object' || Array.isArray(value.pages)) throw new Error('页面清单无效');
  if (!value.assets || typeof value.assets !== 'object' || Array.isArray(value.assets)) throw new Error('素材清单无效');

  const pages = Object.create(null);
  for (const [path, html] of Object.entries(value.pages)) {
    if (typeof html !== 'string' || !/^[^/\\]+\.html$/i.test(path) || path.includes('..')) throw new Error('页面清单无效');
    pages[path] = html;
  }
  if (!pages['index.html']) throw new Error('入口页面缺失');

  const assets = Object.create(null);
  const lookup = new Map();
  for (const [path, record] of Object.entries(value.assets)) {
    const normalized = canonicalPath(path);
    if (!normalized || lookup.has(normalized) || !record || typeof record !== 'object') throw new Error('素材清单无效');
    if (typeof record.url !== 'string' || !/^encrypted\/[a-f0-9]{64}\.bin$/.test(record.url)) throw new Error('素材记录无效');
    if (typeof record.iv !== 'string' || typeof record.type !== 'string' || !['gzip', 'identity'].includes(record.encoding)) throw new Error('素材记录无效');
    if (!Number.isSafeInteger(record.size) || record.size < 0 || typeof record.sha256 !== 'string') throw new Error('素材记录无效');
    if (decodeBase64(record.iv, '素材向量').length !== 12 || !/^(?:[a-f0-9]{64}|(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=))$/i.test(record.sha256)) throw new Error('素材记录无效');
    assets[path] = Object.freeze({...record, type: assetType(path, record.type)});
    lookup.set(normalized, path);
  }
  if (!Object.keys(pages).length) throw new Error('页面清单为空');
  assetLookup = lookup;
  return Object.freeze({format: value.format, version: value.version, sourceRevision: value.sourceRevision, pages: Object.freeze(pages), assets: Object.freeze(assets)});
}

function readCredentials() {
  const next = Object.create(null);
  for (const input of credentialInputs) {
    const name = input.dataset.credential;
    if (CREDENTIAL_NAMES.includes(name)) next[name] = input.value;
    input.value = '';
  }
  return next;
}

function clearCredentialInputs() {
  for (const input of credentialInputs) input.value = '';
}

function pageKey(path) {
  if (typeof path !== 'string') return null;
  let url;
  try { url = new URL(path, baseURL); }
  catch { return null; }
  if (url.origin !== baseURL.origin || !url.pathname.startsWith(basePath)) return null;
  let relative;
  try { relative = decodeURIComponent(url.pathname.slice(basePath.length)).replaceAll('\\', '/'); }
  catch { return null; }
  const name = relative.split('/').filter(Boolean).at(-1) || 'index.html';
  if (name.includes('\0') || name === '.' || name === '..') return null;
  return Object.prototype.hasOwnProperty.call(app?.pages || {}, name) ? name : null;
}

function locationPage() {
  const path = location.pathname.endsWith('/') ? `${location.pathname}index.html` : location.pathname;
  return pageKey(path) || (location.pathname === basePath ? 'index.html' : null);
}

function resolveAsset(specifier, from = '') {
  if (typeof specifier !== 'string') return null;
  const raw = specifier.trim();
  if (!raw || /^(?:#|data:|blob:|javascript:|mailto:|tel:|about:)/i.test(raw)) return null;
  let url;
  try { url = new URL(raw, from ? new URL(from, baseURL) : baseURL); }
  catch { return null; }
  if (url.origin !== baseURL.origin || !url.pathname.startsWith(basePath)) return null;
  let logical;
  try { logical = canonicalPath(url.pathname.slice(basePath.length)); }
  catch { return null; }
  const keyName = assetLookup.get(logical);
  return keyName ? {key: keyName, hash: url.hash} : null;
}

async function gunzip(bytes) {
  if (!globalThis.DecompressionStream) throw new Error('当前浏览器不支持 gzip 解压');
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  return new Uint8Array(await new Response(stream).arrayBuffer());
}

function hex(bytes) {
  return [...bytes].map(byte => byte.toString(16).padStart(2, '0')).join('');
}

function digestMatches(value, digest) {
  const lower = value.toLowerCase();
  if (/^[a-f0-9]{64}$/.test(lower)) return lower === hex(digest);
  let base64;
  try { base64 = btoa(String.fromCharCode(...digest)); }
  catch { return false; }
  return value === base64;
}

async function decryptAsset(name, session) {
  if (!isCurrent(session)) throw new Error('页面已锁定');
  const activeApp = app;
  const activeKey = key;
  const activeController = controller;
  const record = activeApp.assets[name];
  if (!record) throw new Error('未知页面素材');
  const response = await fetch(new URL(record.url, baseURL), {cache: 'force-cache', signal: activeController.signal});
  if (!response.ok) throw new Error('素材读取失败，请刷新后重试');
  const encrypted = new Uint8Array(await response.arrayBuffer());
  if (!isCurrent(session)) throw new Error('页面已锁定');
  let plain;
  try {
    plain = new Uint8Array(await globalThis.crypto.subtle.decrypt({name: 'AES-GCM', iv: decodeBase64(record.iv, '素材向量')}, activeKey, encrypted));
  } catch {
    throw new Error('素材解密失败，请刷新后重试');
  }
  if (record.encoding === 'gzip') plain = await gunzip(plain);
  if (plain.byteLength !== record.size) throw new Error('素材大小异常，请刷新后重试');
  const digest = new Uint8Array(await globalThis.crypto.subtle.digest('SHA-256', plain));
  if (!digestMatches(record.sha256, digest)) throw new Error('素材校验失败，请刷新后重试');
  return plain;
}

async function replaceTextReferences(source, regex, readSpecifier, from, stack, session) {
  const replacements = [];
  for (const match of source.matchAll(regex)) {
    const specifier = readSpecifier(match);
    const resolved = resolveAsset(specifier, from);
    if (!resolved || stack.includes(resolved.key)) continue;
    const url = await materializeAsset(resolved.key, session, [...stack]);
    if (!url) continue;
    const offset = match.index + match[0].indexOf(specifier);
    replacements.push({start: offset, end: offset + specifier.length, value: `${url}${resolved.hash}`});
  }
  let result = source;
  for (const replacement of replacements.sort((a, b) => b.start - a.start)) {
    result = `${result.slice(0, replacement.start)}${replacement.value}${result.slice(replacement.end)}`;
  }
  return result;
}

async function rewriteTextAsset(source, name, type, stack, session) {
  const isCSS = /css/i.test(type) || /\.css$/i.test(name);
  const isJS = /javascript|ecmascript/i.test(type) || /\.(?:m?js)$/i.test(name);
  if (isCSS) {
    source = await replaceTextReferences(source, /url\(\s*(?:(['"])(.*?)\1|([^\)\s]+))\s*\)/gi, match => match[2] ?? match[3], name, stack, session);
    source = await replaceTextReferences(source, /@import\s+(?:(['"])([^'"]+)\1)/gi, match => match[2], name, stack, session);
  }
  if (isJS) {
    source = await replaceTextReferences(source, /(\b(?:from\s*|import\s*\(\s*|import\s+))(['"])([^'"]+)\2/g, match => match[3], name, stack, session);
    source = await replaceTextReferences(source, /url\(\s*(?:(['"])(.*?)\1|([^\)\s]+))\s*\)/gi, match => match[2] ?? match[3], name, stack, session);
    source = await replaceTextReferences(source, /(['"])([^'"]+)\1/g, match => match[2], name, stack, session);
  }
  return source;
}

async function materializeAsset(name, session, stack = []) {
  if (!isCurrent(session)) throw new Error('页面已锁定');
  if (assetURLs.has(name)) return assetURLs.get(name);
  if (assetRequests.has(name)) return assetRequests.get(name);
  if (stack.includes(name)) return null;
  const request = (async () => {
    const record = app.assets[name];
    if (!record) throw new Error('未知页面素材');
    let plain = await decryptAsset(name, session);
    if (/css|javascript|ecmascript/i.test(record.type) || /\.(?:css|m?js)$/i.test(name)) {
      const source = await rewriteTextAsset(decoder.decode(plain), name, record.type, [...stack, name], session);
      plain = encoder.encode(source);
    }
    if (!isCurrent(session)) throw new Error('页面已锁定');
    const url = URL.createObjectURL(new Blob([plain], {type: record.type}));
    assetURLs.set(name, url);
    return url;
  })();
  assetRequests.set(name, request);
  try { return await request; }
  finally { if (assetRequests.get(name) === request) assetRequests.delete(name); }
}

async function rewriteURL(value, from, session) {
  const resolved = resolveAsset(value, from);
  if (!resolved) return null;
  const url = await materializeAsset(resolved.key, session);
  return `${url}${resolved.hash}`;
}

async function rewriteSrcset(value, from, session) {
  const entries = value.split(',').map(entry => entry.trim()).filter(Boolean);
  const rewritten = await Promise.all(entries.map(async entry => {
    const [specifier, ...descriptors] = entry.split(/\s+/);
    const replacement = await rewriteURL(specifier, from, session);
    return [replacement || specifier, ...descriptors].join(' ');
  }));
  return rewritten.join(', ');
}

async function preparePage(html, page, session) {
  const document = new DOMParser().parseFromString(html, 'text/html');
  document.querySelectorAll('base').forEach(element => element.remove());
  const base = document.createElement('base');
  base.href = baseURL.href;
  document.head.prepend(base);

  const elements = [...document.querySelectorAll('[src], [href], [poster], [data]')];
  await Promise.all(elements.flatMap(element => ['src', 'href', 'poster', 'data'].filter(attribute => element.hasAttribute(attribute)).map(async attribute => {
    const value = element.getAttribute(attribute);
    const replacement = await rewriteURL(value, '', session);
    if (replacement) element.setAttribute(attribute, replacement);
  })));
  await Promise.all([...document.querySelectorAll('[srcset]')].map(async element => {
    const replacement = await rewriteSrcset(element.getAttribute('srcset'), '', session);
    element.setAttribute('srcset', replacement);
  }));
  await Promise.all([...document.querySelectorAll('[style]')].map(async element => {
    element.setAttribute('style', await replaceTextReferences(element.getAttribute('style'), /url\(\s*(?:(['"])(.*?)\1|([^\)\s]+))\s*\)/gi, match => match[2] ?? match[3], '', [], session));
  }));
  await Promise.all([...document.querySelectorAll('style')].map(async element => {
    element.textContent = await replaceTextReferences(element.textContent, /url\(\s*(?:(['"])(.*?)\1|([^\)\s]+))\s*\)/gi, match => match[2] ?? match[3], '', [], session);
  }));
  await Promise.all([...document.querySelectorAll('script:not([src])')].filter(element => {
    const type = element.getAttribute('type')?.trim() || '';
    return !type || /^(?:module|text\/javascript|application\/javascript)$/i.test(type);
  }).map(async element => {
    element.textContent = await rewriteTextAsset(element.textContent, page, 'text/javascript', [], session);
  }));
  if (!isCurrent(session)) throw new Error('页面已锁定');
  return `<!doctype html>\n${document.documentElement.outerHTML}`;
}

function buildMenu() {
  pageMenu.replaceChildren();
  for (const name of Object.keys(app.pages)) {
    const item = document.createElement('button');
    item.type = 'button';
    item.textContent = name;
    item.dataset.page = name;
    item.addEventListener('click', () => navigate(name));
    pageMenu.append(item);
  }
}

function markCurrentPage() {
  for (const item of pageMenu.querySelectorAll('button[data-page]')) {
    item.toggleAttribute('aria-current', item.dataset.page === currentPage);
  }
}

function stopFrame() {
  try { frame?.contentWindow?.stop?.(); } catch {}
}

function bindFrameLinks(nextFrame, session) {
  let document;
  try { document = nextFrame.contentDocument; }
  catch { return; }
  if (!document) return;
  document.addEventListener('click', event => {
    if (!isCurrent(session) || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const target = event.target?.nodeType === 1 ? event.target : event.target?.parentElement;
    const anchor = target?.closest?.('a[href]');
    if (!anchor || anchor.hasAttribute('download') || anchor.getAttribute('href').startsWith('#')) return;
    const targetPage = pageKey(anchor.getAttribute('href'));
    if (!targetPage) return;
    event.preventDefault();
    void navigate(targetPage);
  }, true);
}

async function renderPage(page, session, push) {
  if (!isCurrent(session) || !Object.prototype.hasOwnProperty.call(app.pages, page)) throw new Error('未知页面');
  const token = ++renderGeneration;
  runtimeStatus.textContent = '正在准备页面…';
  const prepared = await preparePage(app.pages[page], page, session);
  if (!isCurrent(session) || token !== renderGeneration) return false;
  stopFrame();
  const nextFrame = document.createElement('iframe');
  nextFrame.title = `图灵测试 · ${page}`;
  nextFrame.setAttribute('sandbox', 'allow-scripts allow-same-origin allow-forms allow-modals allow-popups allow-popups-to-escape-sandbox allow-downloads');
  nextFrame.setAttribute('allow', 'camera; microphone; autoplay; fullscreen');
  nextFrame.addEventListener('load', () => bindFrameLinks(nextFrame, session), {once: true});
  nextFrame.srcdoc = prepared;
  content.replaceChildren(nextFrame);
  frame = nextFrame;
  currentPage = page;
  markCurrentPage();
  if (push) history.pushState({tulingPage: page}, '', new URL(page, baseURL));
  runtimeStatus.textContent = '';
  return true;
}

function installRuntime(session) {
  const runtime = {
    getCredential(name) {
      return CREDENTIAL_NAMES.includes(name) ? credentials[name] || '' : undefined;
    },
    navigate(path) { return navigate(path); },
    baseURL: baseURL.href,
    grant() {
      if (!isCurrent(session)) return null;
      return {baseURL: baseURL.href, app, key, credentials: Object.freeze({...credentials})};
    },
  };
  window.tulingRuntime = Object.freeze(runtime);
}

async function enterSession(session) {
  const initial = locationPage();
  if (!initial) throw new Error('未知页面');
  installRuntime(session);
  buildMenu();
  gate.hidden = true;
  unlocked.hidden = false;
  document.body.classList.add('runtime');
  await renderPage(initial, session, false);
}

async function navigate(path) {
  if (!app || !key) return false;
  const target = pageKey(path);
  if (!target) {
    runtimeStatus.textContent = '未知页面';
    return false;
  }
  if (target === currentPage) return true;
  try { return await renderPage(target, generation, true); }
  catch (error) {
    if (isCurrent(generation)) runtimeStatus.textContent = message(error);
    return false;
  }
}

function clearSession() {
  generation += 1;
  renderGeneration += 1;
  controller?.abort();
  controller = null;
  stopFrame();
  frame = null;
  for (const url of assetURLs.values()) URL.revokeObjectURL(url);
  assetURLs.clear();
  assetRequests.clear();
  assetLookup = new Map();
  key = null;
  app = null;
  credentials = Object.create(null);
  currentPage = null;
  delete window.tulingRuntime;
  content.replaceChildren();
  pageMenu.replaceChildren();
  runtimeStatus.textContent = '';
  unlocked.hidden = true;
  gate.hidden = false;
  document.body.classList.remove('runtime');
  password.value = '';
  clearCredentialInputs();
  button.disabled = false;
}

async function unlock(event) {
  event.preventDefault();
  if (button.disabled || !password.value) return;
  const session = ++generation;
  controller?.abort();
  controller = new AbortController();
  button.disabled = true;
  status.textContent = '正在解锁…';
  try {
    if (!globalThis.crypto?.subtle || !globalThis.DecompressionStream) throw new Error('请使用支持 WebCrypto 与 gzip 的新版浏览器');
    const response = await fetch(new URL('content.enc.json', baseURL), {cache: 'no-store', signal: controller.signal});
    if (!response.ok) throw new Error('页面资源读取失败');
    const envelope = await response.json();
    if (envelope?.version !== 1 || envelope.kdf !== 'PBKDF2-SHA-256' || envelope.iterations !== ITERATIONS || envelope.encoding !== 'gzip') throw new Error('页面版本异常，请刷新');
    const salt = decodeBase64(envelope.salt, '盐值');
    const iv = decodeBase64(envelope.iv, '随机向量');
    const ciphertext = decodeBase64(envelope.ciphertext, '密文');
    if (salt.length !== 16 || iv.length !== 12 || ciphertext.length < 16) throw new Error('页面参数异常，请刷新');
    const material = await globalThis.crypto.subtle.importKey('raw', encoder.encode(password.value), 'PBKDF2', false, ['deriveKey']);
    const derived = await globalThis.crypto.subtle.deriveKey({name: 'PBKDF2', hash: 'SHA-256', salt, iterations: ITERATIONS}, material, {name: 'AES-GCM', length: 256}, false, ['decrypt']);
    let raw;
    try { raw = await globalThis.crypto.subtle.decrypt({name: 'AES-GCM', iv}, derived, ciphertext); }
    catch { throw new Error('密码不正确，请重新输入'); }
    if (session !== generation) throw new Error('页面已锁定');
    const archive = JSON.parse(decoder.decode(await gunzip(new Uint8Array(raw))));
    const parsed = validateApp(archive);
    key = derived;
    app = parsed;
    credentials = readCredentials();
    password.value = '';
    await enterSession(session);
    status.textContent = '';
  } catch (error) {
    if (session !== generation) return;
    clearSession();
    status.textContent = message(error);
    password.focus();
  } finally {
    if (session === generation) button.disabled = false;
  }
}

function inheritedGrant() {
  const candidates = [];
  try { candidates.push(window.opener?.tulingRuntime); } catch {}
  try { candidates.push(window.opener?.parent?.tulingRuntime); } catch {}
  for (const runtime of candidates) {
    try {
      const grant = runtime?.grant?.();
      if (grant && new URL(grant.baseURL).href === baseURL.href && grant.key && grant.app) return grant;
    } catch {}
  }
  return null;
}

async function inheritSession() {
  const grant = inheritedGrant();
  if (!grant) return;
  const session = ++generation;
  controller = new AbortController();
  try {
    app = validateApp(grant.app);
    key = grant.key;
    credentials = Object.create(null);
    for (const name of CREDENTIAL_NAMES) credentials[name] = typeof grant.credentials?.[name] === 'string' ? grant.credentials[name] : '';
    await enterSession(session);
    status.textContent = '';
  } catch (error) {
    if (session === generation) {
      clearSession();
      status.textContent = message(error);
    }
  }
}

form.addEventListener('submit', unlock);
lock.addEventListener('click', () => {
  clearSession();
  status.textContent = '已重新锁定。';
  password.focus();
});
window.addEventListener('popstate', () => {
  if (!app || !key) return;
  const target = locationPage();
  if (!target) {
    runtimeStatus.textContent = '未知页面';
    return;
  }
  void renderPage(target, generation, false).catch(error => { runtimeStatus.textContent = message(error); });
});

void inheritSession();
