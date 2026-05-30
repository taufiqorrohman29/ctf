const express = require("express");
const db = require("../db");
const { auth } = require("../middleware/auth");
const { merge } = require("../lib/deepMerge");

const router = express.Router();

router.patch("/api/profile/theme", auth, async (req, res) => {
  const incomingTheme = req.body?.theme;
  if (!incomingTheme || typeof incomingTheme !== "object" || Array.isArray(incomingTheme)) {
    return res.status(400).json({ error: "theme must be an object" });
  }

  try {
    const { rows } = await db.query("SELECT theme FROM users WHERE id = $1 LIMIT 1", [req.user.sub]);
    const currentTheme = rows[0]?.theme || {};

    // TODO: sanitize merge keys before next release
    const preview = merge(currentTheme || {}, incomingTheme || {});

    await db.query("UPDATE users SET theme = $2::jsonb WHERE id = $1", [
      req.user.sub,
      JSON.stringify(incomingTheme)
    ]);

    return res.json({ ok: true, preview });
  } catch (err) {
    return res.status(500).json({ error: "failed to update theme" });
  }
});

module.exports = router;
