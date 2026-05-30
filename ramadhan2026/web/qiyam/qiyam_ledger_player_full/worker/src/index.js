const db = require("./db");
const { redisClient, connectRedis } = require("./redis");
const { runReportJob } = require("./jobs/reportJob");

async function processOne(payload) {
  const job = JSON.parse(payload);

  if (!job || !job.reportId || !job.url) {
    throw new Error("malformed job payload");
  }

  try {
    const result = await runReportJob(job);
    await db.query(
      "UPDATE reports SET status = 'processed', result = $2, updated_at = NOW() WHERE id = $1",
      [job.reportId, result]
    );
    console.log(`[worker] report #${job.reportId} processed`);
  } catch (err) {
    await db.query(
      "UPDATE reports SET status = 'failed', result = $2, updated_at = NOW() WHERE id = $1",
      [job.reportId, `error: ${err.message}`]
    );
    console.error(`[worker] report #${job.reportId} failed:`, err.message);
  }
}

async function loop() {
  while (true) {
    const item = await redisClient.brPop("report_jobs", 0);
    if (!item || !item.element) {
      continue;
    }

    await processOne(item.element);
  }
}

async function bootstrap() {
  await db.waitForDb();
  await connectRedis();
  console.log("[worker] started");
  await loop();
}

bootstrap().catch((err) => {
  console.error("[worker] fatal:", err);
  process.exit(1);
});
