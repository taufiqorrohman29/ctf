const { createClient } = require("redis");
const config = require("./config");

const redisClient = createClient({ url: config.redisUrl });

redisClient.on("error", (err) => {
  console.error("[worker-redis]", err.message);
});

async function connectRedis(maxAttempts = 30) {
  for (let i = 1; i <= maxAttempts; i += 1) {
    try {
      if (!redisClient.isOpen) {
        await redisClient.connect();
      }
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
  redisClient,
  connectRedis
};
