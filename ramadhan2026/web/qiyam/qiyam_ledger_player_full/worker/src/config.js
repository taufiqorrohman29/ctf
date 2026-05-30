module.exports = {
  db: {
    host: process.env.DB_HOST || "postgres",
    port: Number.parseInt(process.env.DB_PORT || "5432", 10),
    database: process.env.DB_NAME || "qiyam",
    user: process.env.DB_USER || "qiyam",
    password: process.env.DB_PASSWORD || "qiyam"
  },
  redisUrl: process.env.REDIS_URL || "redis://redis:6379"
};
