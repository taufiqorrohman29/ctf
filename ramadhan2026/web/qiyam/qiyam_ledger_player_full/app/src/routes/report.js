const express = require("express");
const db = require("../db");
const { redisClient } = require("../redis");
const { auth } = require("../middleware/auth");

const router = express.Router();

router.post("/api/report", auth, async (req, res) => {
  const url = String(req.body?.url || "").trim();
  if (!url || url.length > 800) {
    return res.status(400).json({ error: "invalid url" });
  }

  try {
    const { rows: themeRows } = await db.query("SELECT theme FROM users WHERE id = $1", [req.user.sub]);
    const theme = themeRows[0]?.theme || {};

    const { rows } = await db.query(
      "INSERT INTO reports (user_id, url, status, result) VALUES ($1, $2, 'queued', 'queued for moderator review') RETURNING id",
      [req.user.sub, url]
    );

    const reportId = rows[0].id;

    await redisClient.lPush(
      "report_jobs",
      JSON.stringify({
        reportId,
        url,
        theme
      })
    );

    return res.json({ ok: true, id: reportId });
  } catch (err) {
    return res.status(500).json({ error: "failed to queue report" });
  }
});

router.get("/api/report/:id", auth, async (req, res) => {
  const reportId = Number.parseInt(req.params.id, 10);
  if (!Number.isInteger(reportId) || reportId < 1) {
    return res.status(400).json({ error: "invalid report id" });
  }

  try {
    const { rows } = await db.query(
      "SELECT id, user_id, url, status, result, created_at, updated_at FROM reports WHERE id = $1",
      [reportId]
    );

    const report = rows[0];
    if (!report) {
      return res.status(404).json({ error: "report not found" });
    }

    if (report.user_id !== req.user.sub && req.user.role !== "admin") {
      return res.status(403).json({ error: "forbidden" });
    }

    return res.json({
      id: report.id,
      url: report.url,
      status: report.status,
      result: report.result,
      created_at: report.created_at,
      updated_at: report.updated_at
    });
  } catch (err) {
    return res.status(500).json({ error: "failed to get report" });
  }
});

module.exports = router;
