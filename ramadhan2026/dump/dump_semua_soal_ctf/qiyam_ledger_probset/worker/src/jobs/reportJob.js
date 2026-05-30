const { merge } = require("../lib/deepMerge");
const { fetchWithPolicy } = require("../lib/fetcher");

async function runReportJob(job) {
  const baseOptions = {
    timeout: 3000,
    maxSize: 4096
  };

  const options = merge(baseOptions, job.theme || {});
  const body = await fetchWithPolicy(job.url, options);
  const maxSize = Number.isInteger(options.maxSize) ? options.maxSize : 4096;
  return body.slice(0, maxSize);
}

module.exports = {
  runReportJob
};
