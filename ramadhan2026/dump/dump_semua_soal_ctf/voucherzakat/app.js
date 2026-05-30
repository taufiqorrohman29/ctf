const express = require("express");
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

require("dotenv").config();

const app = express();

const PORT = Number.parseInt(process.env.PORT || "3000", 10);
const SESSION_COOKIE = "voucher_session";
const DATA_DIR = path.join(__dirname, "data");
const USERS_FILE = path.join(DATA_DIR, "users.json");
const TEMPLATE_DIR = path.join(__dirname, "templates");

const SESSION_SECRET = process.env.SESSION_SECRET || "dev-session-secret-change-me";
const FLAG = process.env.FLAG || "RAMADHAN{dummy_flag_for_local_dev}";
const ADMIN_PASSWORD = process.env.ADMIN_PASSWORD || crypto.randomBytes(24).toString("hex");

app.disable("x-powered-by");
app.set("view engine", "ejs");
app.set("views", path.join(__dirname, "views"));

app.use(express.urlencoded({ extended: false }));
app.use(express.json());
app.use(express.static(path.join(__dirname, "public")));
app.use("/static", express.static(path.join(__dirname, "public")));

function sha256(input) {
  return crypto.createHash("sha256").update(input).digest("hex");
}

function ensureDataStore() {
  fs.mkdirSync(DATA_DIR, { recursive: true });

  if (!fs.existsSync(USERS_FILE)) {
    const bootstrapUsers = [
      {
        id: 1,
        username: "amil_admin",
        passwordHash: sha256(ADMIN_PASSWORD),
        role: "admin",
      },
    ];
    fs.writeFileSync(USERS_FILE, JSON.stringify(bootstrapUsers, null, 2), "utf8");
  }
}

function readUsers() {
  try {
    const data = fs.readFileSync(USERS_FILE, "utf8");
    const parsed = JSON.parse(data);
    return Array.isArray(parsed) ? parsed : [];
  } catch (error) {
    return [];
  }
}

function writeUsers(users) {
  fs.writeFileSync(USERS_FILE, JSON.stringify(users, null, 2), "utf8");
}

function parseCookies(req) {
  const header = req.headers.cookie || "";
  const cookies = {};

  if (!header) {
    return cookies;
  }

  const parts = header.split(";");
  for (const part of parts) {
    const index = part.indexOf("=");
    if (index === -1) {
      continue;
    }

    const key = part.slice(0, index).trim();
    const value = part.slice(index + 1).trim();

    if (!key) {
      continue;
    }

    try {
      cookies[key] = decodeURIComponent(value);
    } catch (error) {
      cookies[key] = value;
    }
  }

  return cookies;
}

function safeEqualHex(a, b) {
  const aBuffer = Buffer.from(a, "utf8");
  const bBuffer = Buffer.from(b, "utf8");

  if (aBuffer.length !== bBuffer.length) {
    return false;
  }

  return crypto.timingSafeEqual(aBuffer, bBuffer);
}

function signPayload(base64Payload) {
  return crypto.createHmac("sha256", SESSION_SECRET).update(base64Payload).digest("hex");
}

function encodeSession(payloadObject) {
  const payload = Buffer.from(JSON.stringify(payloadObject), "utf8").toString("base64url");
  const signature = signPayload(payload);
  return `${payload}.${signature}`;
}

function decodeSession(rawCookie) {
  if (!rawCookie || typeof rawCookie !== "string") {
    return null;
  }

  const separator = rawCookie.lastIndexOf(".");
  if (separator === -1) {
    return null;
  }

  const payload = rawCookie.slice(0, separator);
  const signature = rawCookie.slice(separator + 1);

  if (!payload || !signature) {
    return null;
  }

  const expectedSignature = signPayload(payload);
  if (!safeEqualHex(signature, expectedSignature)) {
    return null;
  }

  try {
    const decoded = Buffer.from(payload, "base64url").toString("utf8");
    const parsed = JSON.parse(decoded);

    if (!parsed || typeof parsed !== "object") {
      return null;
    }

    if (!parsed.username || !parsed.role) {
      return null;
    }

    return parsed;
  } catch (error) {
    return null;
  }
}

function setSessionCookie(res, user) {
  const sessionPayload = {
    uid: user.id,
    username: user.username,
    role: user.role,
    iat: Date.now(),
  };

  const token = encodeSession(sessionPayload);
  res.setHeader(
    "Set-Cookie",
    `${SESSION_COOKIE}=${encodeURIComponent(token)}; Path=/; HttpOnly; SameSite=Lax`
  );
}

function clearSessionCookie(res) {
  res.setHeader(
    "Set-Cookie",
    `${SESSION_COOKIE}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0`
  );
}

function requireAuth(req, res, next) {
  if (!req.user) {
    return res.redirect("/login");
  }
  return next();
}

function requireAdmin(req, res, next) {
  if (!req.user || req.user.role !== "admin") {
    return res.status(403).render("error", {
      title: "Akses Ditolak",
      code: 403,
      message: "Panel ini hanya untuk amil dengan hak admin.",
    });
  }
  return next();
}

function validateRegistrationInput(username, password) {
  const cleanedUsername = String(username || "").trim();
  const cleanedPassword = String(password || "");

  if (!/^[a-zA-Z0-9_]{3,24}$/.test(cleanedUsername)) {
    return "Username harus 3-24 karakter (huruf/angka/underscore).";
  }

  if (cleanedPassword.length < 6 || cleanedPassword.length > 64) {
    return "Password harus 6-64 karakter.";
  }

  return null;
}

function getTemplateList() {
  try {
    return fs
      .readdirSync(TEMPLATE_DIR)
      .filter((name) => name.endsWith(".html"))
      .sort();
  } catch (error) {
    return [];
  }
}

ensureDataStore();

app.use((req, res, next) => {
  const cookies = parseCookies(req);
  const user = decodeSession(cookies[SESSION_COOKIE]);
  req.cookies = cookies;
  req.user = user;
  res.locals.currentUser = user;
  res.locals.currentPath = req.path;
  return next();
});

app.get("/", (req, res) => {
  res.render("index", {
    title: "Voucher Zakat Ramadhan",
    stats: {
      totalMustahik: 1247,
      totalVoucherDisalurkan: 3812,
      campaignProgress: "78%",
    },
  });
});

app.get("/register", (req, res) => {
  if (req.user) {
    return res.redirect("/dashboard");
  }

  return res.render("register", {
    title: "Daftar Akun",
    error: null,
    formValue: { username: "" },
  });
});

app.post("/register", (req, res) => {
  const { username, password } = req.body;
  const validationError = validateRegistrationInput(username, password);

  if (validationError) {
    return res.status(400).render("register", {
      title: "Daftar Akun",
      error: validationError,
      formValue: { username: String(username || "") },
    });
  }

  const users = readUsers();
  const normalized = String(username).trim().toLowerCase();
  const alreadyExists = users.some((user) => user.username.toLowerCase() === normalized);

  if (alreadyExists) {
    return res.status(409).render("register", {
      title: "Daftar Akun",
      error: "Username sudah dipakai.",
      formValue: { username: String(username || "") },
    });
  }

  const nextId = users.reduce((max, user) => Math.max(max, user.id), 0) + 1;
  const newUser = {
    id: nextId,
    username: String(username).trim(),
    passwordHash: sha256(String(password)),
    role: "user",
  };

  users.push(newUser);
  writeUsers(users);
  setSessionCookie(res, newUser);

  return res.redirect("/dashboard");
});

app.get("/login", (req, res) => {
  if (req.user) {
    return res.redirect("/dashboard");
  }

  return res.render("login", {
    title: "Masuk",
    error: null,
    formValue: { username: "" },
  });
});

app.post("/login", (req, res) => {
  const username = String(req.body.username || "").trim();
  const password = String(req.body.password || "");

  const users = readUsers();
  const user = users.find((candidate) => candidate.username === username);

  if (!user || user.passwordHash !== sha256(password)) {
    return res.status(401).render("login", {
      title: "Masuk",
      error: "Username atau password salah.",
      formValue: { username },
    });
  }

  setSessionCookie(res, user);
  return res.redirect("/dashboard");
});

app.post("/logout", (req, res) => {
  clearSessionCookie(res);
  return res.redirect("/");
});

app.get("/dashboard", requireAuth, (req, res) => {
  const templates = getTemplateList();
  res.render("dashboard", {
    title: "Dashboard Voucher",
    templates,
    cards: [
      { label: "Voucher Aktif", value: "12", note: "Jenis bantuan pokok" },
      { label: "Distribusi Hari Ini", value: "84", note: "Terverifikasi RT/RW" },
      { label: "Batch Penyaluran", value: "Ramadhan-07", note: "Zona Jakarta Timur" },
    ],
  });
});

app.get("/api/voucher/preview", requireAuth, (req, res) => {
  const rawTemplate = String(req.query.template || "voucher-basic.html");

  if (!rawTemplate || rawTemplate.length > 200) {
    return res.status(400).type("text/plain").send("Parameter template tidak valid.");
  }

  // TODO: harden this flow by validating after decoding and enforcing base path.
  const strippedOnce = rawTemplate.replace("../", "");

  let decodedTemplate;
  try {
    decodedTemplate = decodeURIComponent(strippedOnce);
  } catch (error) {
    return res.status(400).type("text/plain").send("Template encoding tidak valid.");
  }

  const finalPath = path.join(TEMPLATE_DIR, decodedTemplate);

  fs.readFile(finalPath, "utf8", (error, fileContent) => {
    if (error) {
      return res.status(404).type("text/plain").send("Template tidak ditemukan.");
    }

    return res.type("text/html").send(fileContent);
  });
});

app.get("/admin", requireAdmin, (req, res) => {
  res.render("admin", {
    title: "Panel Amil Admin",
  });
});

app.get("/admin/flag", requireAdmin, (req, res) => {
  res.render("flag", {
    title: "Flag Vault",
    flag: FLAG,
  });
});

app.get("/healthz", (_req, res) => {
  res.type("application/json").send(JSON.stringify({ status: "ok" }));
});

app.use((req, res) => {
  res.status(404).render("error", {
    title: "Halaman Tidak Ada",
    code: 404,
    message: `Rute ${req.path} tidak ditemukan.`,
  });
});

app.use((error, _req, res, _next) => {
  console.error(error);
  res.status(500).render("error", {
    title: "Internal Error",
    code: 500,
    message: "Terjadi gangguan sementara pada layanan voucher.",
  });
});

app.listen(PORT, () => {
  console.log(`Voucher Zakat listening on port ${PORT}`);
});
