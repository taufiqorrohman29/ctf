const express = require("express");
const fs = require("fs");
const path = require("path");
const jwt = require("jsonwebtoken");
const config = require("../config");

const router = express.Router();

router.get("/internal/debug/jwk", (req, res) => {
  const token = String(req.query.token || "");

  try {
    const decoded = jwt.decode(token, { complete: true }) || {};
    const kid = decoded.header?.kid || "default.pem";
    const pem = fs.readFileSync(path.join(config.keysDirPublic, kid), "utf8");
    return res.type("text/plain").send(pem);
  } catch (err) {
    return res.status(404).json({ error: "key not found" });
  }
});

router.get("/internal/health", (req, res) => {
  res.json({ ok: true, internal: true });
});

module.exports = router;
