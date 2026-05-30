const express = require("express");
const config = require("./config");
const db = require("./db");
const { connectRedis } = require("./redis");
const { ensureRuntimeSecrets } = require("./lib/keys");

const authRoutes = require("./routes/auth");
const profileRoutes = require("./routes/profile");
const reportRoutes = require("./routes/report");
const adminRoutes = require("./routes/admin");
const internalRoutes = require("./routes/internal");

async function bootstrap() {
  ensureRuntimeSecrets();
  await db.waitForDb();
  await connectRedis();

  const app = express();
  app.use(express.json({ limit: "256kb" }));

  app.get("/", (_req, res) => {
    res.type("html").send(`<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Qiyam Ledger</title>
    <style>
      :root { color-scheme: light; }
      body {
        margin: 0;
        font-family: "Segoe UI", Tahoma, sans-serif;
        background: linear-gradient(135deg, #f4f8ff 0%, #eefaf2 100%);
        color: #1f2937;
      }
      .wrap {
        max-width: 760px;
        margin: 48px auto;
        background: #ffffff;
        border: 1px solid #dbe4f0;
        border-radius: 14px;
        padding: 28px;
      }
      h1 { margin: 0 0 10px; font-size: 28px; }
      p { margin: 0 0 12px; line-height: 1.5; }
      code { background: #f3f4f6; padding: 2px 6px; border-radius: 6px; }
      ul { margin-top: 8px; }
      li { margin: 6px 0; }
    </style>
  </head>
  <body>
    <main class="wrap">
      <h1>Qiyam Ledger</h1>
      <p>RamadhanCTF challenge service is running.</p>
      <p>Public API base: <code>/api</code></p>
      <ul>
        <li>Health check: <code>/health</code></li>
        <li>Register: <code>POST /api/register</code></li>
        <li>Login: <code>POST /api/login</code></li>
        <li>Report flow: <code>POST /api/report</code></li>
      </ul>
    </main>
  </body>
</html>`);
  });

  app.get("/health", (_req, res) => {
    res.json({ ok: true, service: "app" });
  });

  app.use(authRoutes);
  app.use(profileRoutes);
  app.use(reportRoutes);
  app.use(adminRoutes);
  app.use(internalRoutes);

  app.use((_req, res) => {
    res.status(404).json({ error: "not found" });
  });

  app.listen(config.port, () => {
    console.log(`[app] listening on :${config.port}`);
  });
}

bootstrap().catch((err) => {
  console.error("[app] fatal:", err);
  process.exit(1);
});
