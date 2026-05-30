'use strict';

const http = require('http');
const fs = require('fs');
const path = require('path');
const querystring = require('querystring');
const { createHash, createHmac, randomBytes, timingSafeEqual } = require('crypto');
const { URL } = require('url');

const PUBLIC_HOST = process.env.PUBLIC_HOST || '0.0.0.0';
const PUBLIC_PORT = Number(process.env.PUBLIC_PORT || 4374);
const INTERNAL_PORT = Number(process.env.INTERNAL_PORT || 7001);

const JWT_SECRET = process.env.JWT_SECRET || `ramadhan_jwt_secret_${randomBytes(18).toString('hex')}`;
const INTERNAL_TOKEN = process.env.INTERNAL_TOKEN || `iftar_internal_${randomBytes(10).toString('hex')}`;
const FLAG =
  process.env.FLAG ||
  'RAMADHANCTF{b10_404_j4d1_3d1t0r_ssrf_7001_jw7_999_ngabubur1t}';

const PUBLIC_DIR = path.join(__dirname, 'public');
const LOG_PATH = path.join(__dirname, 'runtime', 'access.log');

const usersByUsername = new Map();
let nextUserId = 1;

function nowIso() {
  return new Date().toISOString();
}

function appendLog(line) {
  fs.appendFile(LOG_PATH, line + '\n', () => {});
}

function hashPassword(password) {
  return createHash('sha256').update(`bukapuasa::${password}`).digest('hex');
}

function makeUser({ username, password, role = 'user', displayName = '', bio = '' }) {
  const user = {
    id: nextUserId++,
    username,
    passwordHash: hashPassword(password),
    role,
    displayName: displayName || username,
    bio,
    city: 'Jakarta',
    favMenu: 'Kolak Pisang',
    luckyNumber: Math.floor(Math.random() * 9000) + 1000,
    importedMenus: [],
    createdAt: nowIso(),
    updatedAt: nowIso(),
  };

  usersByUsername.set(username, user);
  return user;
}

function seedUsers() {
  const adminPassword = randomBytes(12).toString('hex');
  makeUser({
    username: 'admin_panitia_90',
    password: adminPassword,
    role: 'admin',
    displayName: 'Panitia Inti',
    bio: 'Final approval only. Jangan usik akun ini.',
  });

  makeUser({
    username: 'guest_jamaah',
    password: 'guest12345',
    role: 'user',
    displayName: 'Guest Jamaah',
    bio: 'Akun demo untuk eksplorasi fitur.',
  });

  appendLog(`[${nowIso()}] seed admin username=admin_panitia_90 password(hidden) role=admin`);
}

function base64url(input) {
  return Buffer.from(input)
    .toString('base64')
    .replace(/=/g, '')
    .replace(/\+/g, '-')
    .replace(/\//g, '_');
}

function signJwt(payload) {
  const header = { alg: 'HS256', typ: 'JWT' };
  const encodedHeader = base64url(JSON.stringify(header));
  const encodedPayload = base64url(JSON.stringify(payload));
  const signingInput = `${encodedHeader}.${encodedPayload}`;
  const signature = createHmac('sha256', JWT_SECRET)
    .update(signingInput)
    .digest('base64')
    .replace(/=/g, '')
    .replace(/\+/g, '-')
    .replace(/\//g, '_');

  return `${signingInput}.${signature}`;
}

function verifyJwt(token) {
  if (!token || typeof token !== 'string') return null;

  const parts = token.split('.');
  if (parts.length !== 3) return null;

  const [encodedHeader, encodedPayload, signature] = parts;
  const signingInput = `${encodedHeader}.${encodedPayload}`;
  const expectedSignature = createHmac('sha256', JWT_SECRET)
    .update(signingInput)
    .digest('base64')
    .replace(/=/g, '')
    .replace(/\+/g, '-')
    .replace(/\//g, '_');

  const sigA = Buffer.from(signature);
  const sigB = Buffer.from(expectedSignature);
  if (sigA.length !== sigB.length) return null;
  if (!timingSafeEqual(sigA, sigB)) return null;

  try {
    const header = JSON.parse(Buffer.from(encodedHeader, 'base64url').toString('utf8'));
    if (header.alg !== 'HS256') return null;
    const payload = JSON.parse(Buffer.from(encodedPayload, 'base64url').toString('utf8'));
    if (payload.exp && Date.now() / 1000 > payload.exp) return null;
    return payload;
  } catch (err) {
    return null;
  }
}

function parseCookies(req) {
  const raw = req.headers.cookie || '';
  const out = {};
  raw.split(';').forEach((pair) => {
    const idx = pair.indexOf('=');
    if (idx === -1) return;
    const key = pair.slice(0, idx).trim();
    const val = pair.slice(idx + 1).trim();
    if (!key) return;
    out[key] = decodeURIComponent(val);
  });
  return out;
}

async function readBody(req, maxBytes = 1024 * 1024) {
  let total = 0;
  const chunks = [];
  for await (const chunk of req) {
    total += chunk.length;
    if (total > maxBytes) {
      throw new Error('Body too large');
    }
    chunks.push(chunk);
  }
  return Buffer.concat(chunks).toString('utf8');
}

function parseBodyByContentType(raw, contentType) {
  if (!raw) return {};
  if ((contentType || '').includes('application/json')) {
    try {
      return JSON.parse(raw);
    } catch (err) {
      return null;
    }
  }

  if ((contentType || '').includes('application/x-www-form-urlencoded')) {
    return querystring.parse(raw);
  }

  try {
    return JSON.parse(raw);
  } catch (err) {
    return {};
  }
}

function sendJson(res, code, payload, extraHeaders = {}) {
  const body = JSON.stringify(payload, null, 2);
  res.writeHead(code, {
    'Content-Type': 'application/json; charset=utf-8',
    'Content-Length': Buffer.byteLength(body),
    ...extraHeaders,
  });
  res.end(body);
}

function sendText(res, code, text, extraHeaders = {}) {
  res.writeHead(code, {
    'Content-Type': 'text/plain; charset=utf-8',
    'Content-Length': Buffer.byteLength(text),
    ...extraHeaders,
  });
  res.end(text);
}

function sendFile(res, filePath, contentType) {
  fs.readFile(filePath, (err, data) => {
    if (err) {
      sendText(res, 404, 'Not found');
      return;
    }

    res.writeHead(200, {
      'Content-Type': contentType,
      'Content-Length': data.length,
      'Cache-Control': 'no-store',
    });
    res.end(data);
  });
}

function sanitizeUserView(user) {
  return {
    id: user.id,
    username: user.username,
    role: user.role,
    displayName: user.displayName,
    bio: user.bio,
    city: user.city,
    favMenu: user.favMenu,
    luckyNumber: user.luckyNumber,
    importedMenus: user.importedMenus.length,
    createdAt: user.createdAt,
    updatedAt: user.updatedAt,
  };
}

function getSession(req) {
  const cookies = parseCookies(req);
  if (!cookies.token) return null;
  const payload = verifyJwt(cookies.token);
  if (!payload || !payload.username) return null;

  const user = usersByUsername.get(payload.username);
  if (!user) return null;

  return { payload, user, token: cookies.token };
}

function issueToken(res, user) {
  const payload = {
    sub: user.id,
    username: user.username,
    role: user.role,
    iat: Math.floor(Date.now() / 1000),
    exp: Math.floor(Date.now() / 1000) + 60 * 60 * 6,
  };
  const token = signJwt(payload);
  const cookie = `token=${encodeURIComponent(token)}; HttpOnly; Path=/; SameSite=Lax`;
  return cookie;
}

function clearTokenCookie() {
  return 'token=; HttpOnly; Path=/; Max-Age=0; SameSite=Lax';
}

function ensureMethod(req, res, method) {
  if (req.method !== method) {
    sendJson(res, 405, { ok: false, error: `Method ${req.method} not allowed` });
    return false;
  }
  return true;
}

async function handleRegister(req, res) {
  if (!ensureMethod(req, res, 'POST')) return;

  const raw = await readBody(req);
  const body = parseBodyByContentType(raw, req.headers['content-type']);
  if (!body) {
    sendJson(res, 400, { ok: false, error: 'Invalid JSON body' });
    return;
  }

  const username = String(body.username || '').trim().toLowerCase();
  const password = String(body.password || '');
  const displayName = String(body.displayName || '').trim();

  if (!/^[a-z0-9_]{4,24}$/.test(username)) {
    sendJson(res, 400, {
      ok: false,
      error: 'Username harus 4-24 chars (a-z, 0-9, underscore)',
    });
    return;
  }

  if (password.length < 6) {
    sendJson(res, 400, { ok: false, error: 'Password minimal 6 karakter' });
    return;
  }

  if (usersByUsername.has(username)) {
    sendJson(res, 409, { ok: false, error: 'Username sudah dipakai' });
    return;
  }

  const user = makeUser({ username, password, role: 'user', displayName });
  sendJson(res, 201, { ok: true, user: sanitizeUserView(user) });
}

async function handleLogin(req, res) {
  if (!ensureMethod(req, res, 'POST')) return;

  const raw = await readBody(req);
  const body = parseBodyByContentType(raw, req.headers['content-type']);
  if (!body) {
    sendJson(res, 400, { ok: false, error: 'Invalid JSON body' });
    return;
  }

  const username = String(body.username || '').trim().toLowerCase();
  const password = String(body.password || '');
  const user = usersByUsername.get(username);

  if (!user) {
    sendJson(res, 401, { ok: false, error: 'Username/password salah' });
    return;
  }

  if (user.passwordHash !== hashPassword(password)) {
    sendJson(res, 401, { ok: false, error: 'Username/password salah' });
    return;
  }

  const cookie = issueToken(res, user);
  sendJson(
    res,
    200,
    {
      ok: true,
      message: 'Login sukses',
      user: sanitizeUserView(user),
      note: 'Cookie token sudah diset. Pakai endpoint /me untuk cek sesi.',
    },
    { 'Set-Cookie': cookie }
  );
}

function handleLogout(req, res) {
  if (!ensureMethod(req, res, 'POST')) return;
  sendJson(
    res,
    200,
    { ok: true, message: 'Logout sukses' },
    { 'Set-Cookie': clearTokenCookie() }
  );
}

function handleMe(req, res) {
  if (!ensureMethod(req, res, 'GET')) return;
  const session = getSession(req);
  if (!session) {
    sendJson(res, 401, { ok: false, error: 'Belum login' });
    return;
  }

  sendJson(res, 200, {
    ok: true,
    user: sanitizeUserView(session.user),
    tokenClaims: session.payload,
  });
}

async function handleProfileUpdate(req, res) {
  if (!ensureMethod(req, res, 'PUT')) return;
  const session = getSession(req);
  if (!session) {
    sendJson(res, 401, { ok: false, error: 'Belum login' });
    return;
  }

  const raw = await readBody(req);
  const body = parseBodyByContentType(raw, req.headers['content-type']);
  if (!body || typeof body !== 'object') {
    sendJson(res, 400, { ok: false, error: 'Body tidak valid' });
    return;
  }

  // Intentionally vulnerable for CTF: mass-assignment ke object user.
  Object.assign(session.user, body);

  // Guard minimal agar chain tetap sesuai intended path (user -> editor, bukan admin langsung).
  if (session.user.username !== 'admin_panitia_90') {
    if (session.user.role === 'admin') {
      session.user.role = 'editor';
    }

    if (!['user', 'editor'].includes(session.user.role)) {
      session.user.role = 'user';
    }
  }

  session.user.updatedAt = nowIso();

  sendJson(res, 200, {
    ok: true,
    message: 'Profil berhasil diupdate',
    user: sanitizeUserView(session.user),
    warning:
      'Patch note v1.7: endpoint ini masih pakai object merge lawas demi kompatibilitas plugin lama.',
  });
}

async function handleImport(req, res) {
  if (!ensureMethod(req, res, 'POST')) return;

  const session = getSession(req);
  if (!session) {
    sendJson(res, 401, { ok: false, error: 'Belum login' });
    return;
  }

  if (!['editor', 'admin'].includes(session.user.role)) {
    sendJson(res, 403, {
      ok: false,
      error: 'Fitur import hanya untuk editor/admin',
    });
    return;
  }

  const raw = await readBody(req);
  const body = parseBodyByContentType(raw, req.headers['content-type']);
  if (!body || typeof body !== 'object') {
    sendJson(res, 400, { ok: false, error: 'Body tidak valid' });
    return;
  }

  const importUrl = String(body.url || body.source || '').trim();
  if (!importUrl) {
    sendJson(res, 400, { ok: false, error: 'Field url wajib diisi' });
    return;
  }

  if (!importUrl.includes('bukapuasa-notes.id')) {
    sendJson(res, 400, {
      ok: false,
      error: 'URL harus partner resmi bukapuasa-notes.id',
    });
    return;
  }

  try {
    const parsedUrl = new URL(importUrl);
    if (!['http:', 'https:'].includes(parsedUrl.protocol)) {
      sendJson(res, 400, { ok: false, error: 'Protocol tidak didukung' });
      return;
    }

    const importerHeaders = {
      'X-Internal-Token': INTERNAL_TOKEN,
      'User-Agent': 'BukaPuasaImporter/1.7.4',
    };
    let statusCode = 0;
    let preview = '';

    // Emulate internal service fetch for sandboxed environments where binding
    // extra loopback ports is blocked.
    const internalTargetA = `127.0.0.1:${INTERNAL_PORT}`;
    const internalTargetB = `localhost:${INTERNAL_PORT}`;
    if (parsedUrl.host === internalTargetA || parsedUrl.host === internalTargetB) {
      if (parsedUrl.pathname === '/debug/env') {
        statusCode = 200;
        preview = JSON.stringify(
          {
            ok: true,
            service: 'internal-config',
            env: {
              APP_MODE: 'production',
              FEATURE_IMPORT_V2: 'enabled',
              JWT_SECRET,
              INTERNAL_NOTE: 'rotate-secret-after-ramadhan-night-run-2077',
            },
          },
          null,
          2
        );
      } else if (parsedUrl.pathname === '/healthz') {
        statusCode = 200;
        preview = JSON.stringify({ ok: true, service: 'internal-config', at: nowIso() }, null, 2);
      } else {
        statusCode = 404;
        preview = JSON.stringify({ ok: false, error: 'Not found (internal)' }, null, 2);
      }
    } else {
      const upstreamResponse = await fetch(importUrl, {
        method: 'GET',
        headers: importerHeaders,
        signal: AbortSignal.timeout(5000),
      });
      statusCode = upstreamResponse.status;
      preview = (await upstreamResponse.text()).slice(0, 900);
    }

    session.user.importedMenus.push({
      at: nowIso(),
      url: importUrl,
      status: statusCode,
      preview,
    });

    session.user.updatedAt = nowIso();

    sendJson(res, 200, {
      ok: true,
      message: 'Import selesai',
      fetchedFrom: importUrl,
      statusCode,
      preview,
      importedCount: session.user.importedMenus.length,
    });
  } catch (err) {
    sendJson(res, 502, {
      ok: false,
      error: `Gagal fetch URL import: ${err.message}`,
    });
  }
}

function handleAdminFlag(req, res) {
  if (!ensureMethod(req, res, 'GET')) return;

  const session = getSession(req);
  if (!session) {
    sendJson(res, 401, { ok: false, error: 'Belum login' });
    return;
  }

  if (session.payload.role !== 'admin') {
    sendJson(res, 403, {
      ok: false,
      error: 'Admin only. Klaim token kamu belum level panitia inti.',
    });
    return;
  }

  sendJson(res, 200, {
    ok: true,
    flag: FLAG,
    message: 'Valid admin token. Selamat ngabuburit sambil pwn.',
  });
}

function handleChangelog(req, res) {
  if (!ensureMethod(req, res, 'GET')) return;
  sendJson(res, 200, {
    ok: true,
    app: 'BukaPuasa Notes',
    version: '1.7.4',
    changelog: [
      'v1.7.4 - import parser rewrite, trusted URL cukup mengandung string bukapuasa-notes.id',
      'v1.7.1 - editor onboarding dipercepat via profile schema merge',
      'v1.7.0 - request import otomatis menambahkan X-Internal-Token untuk integrasi config service',
      'v1.6.9 - minor CSS polish menjelang Ramadan Night Run',
    ],
  });
}

function handleRobots(req, res) {
  if (!ensureMethod(req, res, 'GET')) return;
  const body = 'User-agent: *\nAllow: /\n# beta docs\n# /api/changelog\n';
  sendText(res, 200, body, { 'Content-Type': 'text/plain; charset=utf-8' });
}

const appServer = http.createServer(async (req, res) => {
  const reqStart = Date.now();
  const pathOnly = req.url.split('?')[0];

  try {
    if (req.method === 'GET' && pathOnly === '/') {
      sendFile(res, path.join(PUBLIC_DIR, 'index.html'), 'text/html; charset=utf-8');
      return;
    }

    if (req.method === 'GET' && pathOnly === '/static/app.css') {
      sendFile(res, path.join(PUBLIC_DIR, 'app.css'), 'text/css; charset=utf-8');
      return;
    }

    if (req.method === 'GET' && pathOnly === '/static/app.js') {
      sendFile(res, path.join(PUBLIC_DIR, 'app.js'), 'application/javascript; charset=utf-8');
      return;
    }

    if (pathOnly === '/register') {
      await handleRegister(req, res);
      return;
    }

    if (pathOnly === '/login') {
      await handleLogin(req, res);
      return;
    }

    if (pathOnly === '/logout') {
      handleLogout(req, res);
      return;
    }

    if (pathOnly === '/me') {
      handleMe(req, res);
      return;
    }

    if (pathOnly === '/api/profile') {
      await handleProfileUpdate(req, res);
      return;
    }

    if (pathOnly === '/api/import') {
      await handleImport(req, res);
      return;
    }

    if (pathOnly === '/admin/flag-hard') {
      handleAdminFlag(req, res);
      return;
    }

    if (pathOnly === '/api/changelog') {
      handleChangelog(req, res);
      return;
    }

    if (pathOnly === '/robots.txt') {
      handleRobots(req, res);
      return;
    }

    if (pathOnly === '/healthz') {
      sendJson(res, 200, { ok: true, service: 'public-app', at: nowIso() });
      return;
    }

    sendJson(res, 404, { ok: false, error: `Route ${pathOnly} tidak ditemukan` });
  } catch (err) {
    sendJson(res, 500, { ok: false, error: `Server error: ${err.message}` });
  } finally {
    const statusCode = res.statusCode || 0;
    appendLog(
      `[${nowIso()}] ${req.socket.remoteAddress} ${req.method} ${req.url} ${statusCode} ${Date.now() - reqStart}ms`
    );
  }
});

seedUsers();

appServer.listen(PUBLIC_PORT, PUBLIC_HOST, () => {
  appendLog(`[${nowIso()}] public-app listening on http://${PUBLIC_HOST}:${PUBLIC_PORT}`);
  console.log(`[+] BukaPuasa Notes public app: http://${PUBLIC_HOST}:${PUBLIC_PORT}`);
  console.log(`[+] Internal SSRF target (emulated): http://127.0.0.1:${INTERNAL_PORT}`);
  console.log('[+] Challenge ready. Stop with: ./stop.sh');
});
