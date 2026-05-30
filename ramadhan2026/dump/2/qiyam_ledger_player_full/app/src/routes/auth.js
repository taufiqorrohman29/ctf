const express = require("express");
const bcrypt = require("bcryptjs");
const db = require("../db");
const { signAccessToken } = require("../lib/keys");

const router = express.Router();

router.post("/api/register", async (req, res) => {
  const username = String(req.body?.username || "").trim();
  const password = String(req.body?.password || "");

  if (!username || !password || username.length > 32 || password.length > 128) {
    return res.status(400).json({ error: "invalid username or password" });
  }

  try {
    const hash = await bcrypt.hash(password, 10);
    await db.query(
      "INSERT INTO users (username, password_hash, role, theme) VALUES ($1, $2, 'user', '{}'::jsonb)",
      [username, hash]
    );
    return res.json({ ok: true });
  } catch (err) {
    if (err.code === "23505") {
      return res.status(409).json({ error: "username already exists" });
    }
    return res.status(500).json({ error: "register failed" });
  }
});

router.post("/api/login", async (req, res) => {
  const username = String(req.body?.username || "").trim();
  const password = String(req.body?.password || "");

  if (!username || !password) {
    return res.status(400).json({ error: "invalid username or password" });
  }

  try {
    const { rows } = await db.query(
      "SELECT id, username, password_hash, role FROM users WHERE username = $1 LIMIT 1",
      [username]
    );

    const user = rows[0];
    if (!user || !user.password_hash) {
      return res.status(401).json({ error: "invalid credentials" });
    }

    const ok = await bcrypt.compare(password, user.password_hash).catch(() => false);
    if (!ok) {
      return res.status(401).json({ error: "invalid credentials" });
    }

    const token = signAccessToken({
      sub: user.id,
      username: user.username,
      role: user.role
    });

    return res.json({ token });
  } catch (err) {
    return res.status(500).json({ error: "login failed" });
  }
});

module.exports = router;
