const jwt = require("jsonwebtoken");
const config = require("../config");
const { getKidFromToken, readPublicKeyByKid } = require("../lib/keys");

function auth(req, res, next) {
  const header = req.headers.authorization || "";
  if (!header.startsWith("Bearer ")) {
    return res.status(401).json({ error: "missing bearer token" });
  }

  const token = header.slice("Bearer ".length);
  try {
    const kid = getKidFromToken(token);
    const publicKey = readPublicKeyByKid(kid);
    const payload = jwt.verify(token, publicKey, {
      algorithms: ["RS256"],
      issuer: config.jwtIssuer
    });

    req.user = payload;
    return next();
  } catch (err) {
    return res.status(401).json({ error: "invalid token" });
  }
}

function requireAdmin(req, res, next) {
  if (!req.user || req.user.role !== "admin") {
    return res.status(403).json({ error: "admin only" });
  }
  return next();
}

module.exports = {
  auth,
  requireAdmin
};
