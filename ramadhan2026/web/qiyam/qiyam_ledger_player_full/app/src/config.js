module.exports = {
  port: Number.parseInt(process.env.PORT || "3000", 10),
  db: {
    host: process.env.DB_HOST || "postgres",
    port: Number.parseInt(process.env.DB_PORT || "5432", 10),
    database: process.env.DB_NAME || "qiyam",
    user: process.env.DB_USER || "qiyam",
    password: process.env.DB_PASSWORD || "qiyam"
  },
  redisUrl: process.env.REDIS_URL || "redis://redis:6379",
  jwtIssuer: process.env.JWT_ISSUER || "qiyam-ledger",
  keysDirPublic: process.env.KEYS_DIR_PUBLIC || "/app/keys/public",
  keysDirPrivate: process.env.KEYS_DIR_PRIVATE || "/app/keys/private",
  flagPath: process.env.FLAG_PATH || "/flag.txt",
  flagValue:
    process.env.FLAG ||
    "RAMADHANCTF{dummy_local_flag_change_me}"
};
