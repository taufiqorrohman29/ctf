const http = require("http");
const https = require("https");

const PRIVATE_HOST_BLOCKLIST = new Set([
  "localhost",
  "127.0.0.1",
  "::1",
  "app",
  "postgres",
  "redis"
]);

function assertAllowed(rawUrl) {
  if (!rawUrl.startsWith("http://notes.ramadhanctf.local")) {
    throw new Error("domain not allowed");
  }
}

function isPrivateIPv4(hostname) {
  return (
    /^10\./.test(hostname) ||
    /^127\./.test(hostname) ||
    /^169\.254\./.test(hostname) ||
    /^192\.168\./.test(hostname) ||
    /^172\.(1[6-9]|2\d|3[0-1])\./.test(hostname)
  );
}

function blockPrivateTargets(rawUrl) {
  const parsed = new URL(rawUrl);
  const host = parsed.hostname.toLowerCase();
  if (PRIVATE_HOST_BLOCKLIST.has(host) || isPrivateIPv4(host)) {
    throw new Error("target host blocked");
  }
}

function httpGetText(rawUrl, timeoutMs, redirectCount = 0) {
  return new Promise((resolve, reject) => {
    const parsed = new URL(rawUrl);
    const client = parsed.protocol === "https:" ? https : http;

    const req = client.request(
      parsed,
      {
        method: "GET",
        timeout: timeoutMs,
        headers: {
          "user-agent": "qiyam-worker/1.0"
        }
      },
      (res) => {
        const status = res.statusCode || 0;
        const location = res.headers.location;

        if (status >= 300 && status < 400 && location && redirectCount < 3) {
          res.resume();
          const nextUrl = new URL(location, parsed).toString();
          resolve(httpGetText(nextUrl, timeoutMs, redirectCount + 1));
          return;
        }

        let body = "";
        res.setEncoding("utf8");
        res.on("data", (chunk) => {
          body += chunk;
          if (body.length > 1024 * 1024) {
            req.destroy(new Error("response too large"));
          }
        });
        res.on("end", () => resolve(body));
      }
    );

    req.on("timeout", () => {
      req.destroy(new Error("request timeout"));
    });
    req.on("error", (err) => reject(err));
    req.end();
  });
}

async function fetchWithPolicy(rawUrl, options) {
  assertAllowed(rawUrl);

  // internal mode is reserved for moderator fetching only.
  if (!options.isInternal) {
    blockPrivateTargets(rawUrl);
  }

  const timeoutMs = Number.isFinite(options.timeout) ? options.timeout : 3000;
  return httpGetText(rawUrl, timeoutMs);
}

module.exports = {
  fetchWithPolicy
};
