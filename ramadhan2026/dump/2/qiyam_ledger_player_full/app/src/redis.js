const { createClient } = require("redis");
const config = require("./config");

const client = createClient({
  url: config.redisUrl
});

client.on("error", (err) => {
  console.error("[redis]", err.message);
});

async function connectRedis(maxAttempts = 30) {
  for (let i = 1; i <= maxAttempts; i += 1) {
    try {
      if (!client.isOpen) {
        await client.connect();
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
  redisClient: client,
  connectRedis
};
