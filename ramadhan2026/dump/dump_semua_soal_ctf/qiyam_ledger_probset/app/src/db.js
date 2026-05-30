const { Pool } = require("pg");
const config = require("./config");

const pool = new Pool(config.db);

async function query(text, params) {
  return pool.query(text, params);
}

async function waitForDb(maxAttempts = 30) {
  for (let i = 1; i <= maxAttempts; i += 1) {
    try {
      await query("SELECT 1");
      return;
    } catch (err) {
      if (i === maxAttempts) {
        throw err;
      }
      await new Promise((resolve) => setTimeout(resolve, 1000));
    }
  }
}

module.exports = {
  pool,
  query,
  waitForDb
};
