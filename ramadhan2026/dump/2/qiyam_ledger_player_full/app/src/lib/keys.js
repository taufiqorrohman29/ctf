const crypto = require("crypto");
const fs = require("fs");
const path = require("path");
const jwt = require("jsonwebtoken");
const config = require("../config");

function ensureDir(dirPath) {
  if (!fs.existsSync(dirPath)) {
    fs.mkdirSync(dirPath, { recursive: true });
  }
}

function ensureKeyPair(name) {
  const privatePath = path.join(config.keysDirPrivate, `${name}.pem`);
  const publicPath = path.join(config.keysDirPublic, `${name}.pem`);

  if (fs.existsSync(privatePath) && fs.existsSync(publicPath)) {
    return;
  }

  const { privateKey, publicKey } = crypto.generateKeyPairSync("rsa", {
    modulusLength: 2048,
    publicKeyEncoding: { type: "spki", format: "pem" },
    privateKeyEncoding: { type: "pkcs8", format: "pem" }
  });

  fs.writeFileSync(privatePath, privateKey, { mode: 0o600 });
  fs.writeFileSync(publicPath, publicKey, { mode: 0o644 });
}

function ensureRuntimeSecrets() {
  ensureDir(config.keysDirPrivate);
  ensureDir(config.keysDirPublic);

  ensureKeyPair("default");
  ensureKeyPair("admin");

  if (!fs.existsSync(config.flagPath)) {
    fs.writeFileSync(config.flagPath, `${config.flagValue}\n`, { mode: 0o644 });
  }
}

function getKidFromToken(token) {
  const decoded = jwt.decode(token, { complete: true }) || {};
  return decoded.header?.kid || "default.pem";
}

function readPublicKeyByKid(kid) {
  const selectedKid = kid || "default.pem";
  return fs.readFileSync(path.join(config.keysDirPublic, selectedKid), "utf8");
}

function readPrivateKey(name) {
  return fs.readFileSync(path.join(config.keysDirPrivate, `${name}.pem`), "utf8");
}

function signAccessToken(claims) {
  const privateKey = readPrivateKey("default");
  return jwt.sign(claims, privateKey, {
    algorithm: "RS256",
    issuer: config.jwtIssuer,
    expiresIn: "2h",
    header: {
      kid: "default.pem"
    }
  });
}

module.exports = {
  ensureRuntimeSecrets,
  getKidFromToken,
  readPublicKeyByKid,
  signAccessToken
};
