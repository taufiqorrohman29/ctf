const output = document.getElementById('output');

function logBlock(title, data) {
  const body = typeof data === 'string' ? data : JSON.stringify(data, null, 2);
  output.textContent = `[${new Date().toLocaleTimeString()}] ${title}\n${body}\n\n` + output.textContent;
}

async function apiFetch(url, options = {}) {
  const opts = {
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  };

  const res = await fetch(url, opts);
  const text = await res.text();

  let parsed;
  try {
    parsed = JSON.parse(text);
  } catch (_) {
    parsed = text;
  }

  return { status: res.status, data: parsed };
}

function parseForm(formEl) {
  const fd = new FormData(formEl);
  return Object.fromEntries(fd.entries());
}

document.getElementById('register-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const payload = parseForm(e.currentTarget);
  const resp = await apiFetch('/register', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
  logBlock('POST /register', resp);
});

document.getElementById('login-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const payload = parseForm(e.currentTarget);
  const resp = await apiFetch('/login', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
  logBlock('POST /login', resp);
});

document.getElementById('logout-btn').addEventListener('click', async () => {
  const resp = await apiFetch('/logout', { method: 'POST', body: '{}' });
  logBlock('POST /logout', resp);
});

document.getElementById('profile-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const payloadRaw = new FormData(e.currentTarget).get('payload');
  let payload;

  try {
    payload = JSON.parse(String(payloadRaw));
  } catch (err) {
    logBlock('PUT /api/profile', { error: 'Payload JSON tidak valid', details: err.message });
    return;
  }

  const resp = await apiFetch('/api/profile', {
    method: 'PUT',
    body: JSON.stringify(payload),
  });
  logBlock('PUT /api/profile', resp);
});

document.getElementById('import-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const payload = parseForm(e.currentTarget);
  const resp = await apiFetch('/api/import', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
  logBlock('POST /api/import', resp);
});

document.getElementById('me-btn').addEventListener('click', async () => {
  const resp = await apiFetch('/me', { method: 'GET' });
  logBlock('GET /me', resp);
});

document.getElementById('flag-btn').addEventListener('click', async () => {
  const resp = await apiFetch('/admin/flag-hard', { method: 'GET' });
  logBlock('GET /admin/flag-hard', resp);
});

document.getElementById('changelog-btn').addEventListener('click', async () => {
  const resp = await apiFetch('/api/changelog', { method: 'GET' });
  logBlock('GET /api/changelog', resp);
});

document.getElementById('clear-output').addEventListener('click', () => {
  output.textContent = 'Console cleared.';
});

logBlock('Boot', {
  message: 'UI ready',
  tips: [
    'Register -> login -> PUT /api/profile role=editor',
    'Use /api/import with a crafted URL for SSRF chain',
    'Forge JWT admin and hit /admin/flag-hard',
  ],
});
