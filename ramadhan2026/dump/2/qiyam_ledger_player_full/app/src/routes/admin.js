const express = require("express");
const ejs = require("ejs");
const { auth, requireAdmin } = require("../middleware/auth");

const router = express.Router();

router.get("/admin/export", auth, requireAdmin, (req, res) => {
  const tpl =
    typeof req.query.tpl === "string" && req.query.tpl.length > 0
      ? req.query.tpl
      : "<h1><%= title %></h1>";

  try {
    const html = ejs.render(tpl, {
      title: "Qiyam Ledger Export",
      generatedAt: new Date().toISOString()
    });
    return res.type("text/html").send(html);
  } catch (err) {
    return res.status(400).send(`render failed: ${err.message}`);
  }
});

module.exports = router;
