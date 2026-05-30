(() => {
  const uploadForm = document.getElementById("upload-form");
  const refreshDocsBtn = document.getElementById("refresh-docs");
  const docListEl = document.getElementById("doc-list");

  const chatForm = document.getElementById("chat-form");
  const clearChatBtn = document.getElementById("clear-chat");
  const chatMsgEl = document.getElementById("chat-msg");

  const sessionEl = document.getElementById("session-id");
  const statusEl = document.getElementById("status");
  const assistantEl = document.getElementById("assistant");
  const traceEl = document.getElementById("tool-trace");
  const retrievedEl = document.getElementById("retrieved");

  let sessionId = `sess_${Math.random().toString(16).slice(2, 10)}`;
  sessionEl.textContent = sessionId;

  const api = async (path, method = "GET", body = null) => {
    const opts = { method, headers: {} };
    if (body !== null) {
      opts.headers["Content-Type"] = "application/json";
      opts.body = JSON.stringify(body);
    }

    const res = await fetch(path, opts);
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const err = data.error || `HTTP ${res.status}`;
      throw new Error(err);
    }
    return data;
  };

  const renderDocs = (docs) => {
    if (!Array.isArray(docs) || !docs.length) {
      docListEl.innerHTML = "<li>belum ada dokumen</li>";
      return;
    }

    docListEl.innerHTML = docs
      .map((doc) => {
        const title = String(doc.title || "untitled");
        const excerpt = String(doc.excerpt || "");
        return `
          <li>
            <div class="title">#${doc.id} ${title}</div>
            <div class="excerpt">${excerpt}</div>
          </li>
        `;
      })
      .join("");
  };

  const refreshDocs = async () => {
    try {
      const data = await api("/api/knowledge/list");
      renderDocs(data.docs || []);
    } catch (err) {
      docListEl.innerHTML = `<li>error: ${err.message}</li>`;
    }
  };

  uploadForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const title = document.getElementById("doc-title").value;
    const content = document.getElementById("doc-content").value;

    statusEl.textContent = "uploading...";
    try {
      const data = await api("/api/knowledge/upload", "POST", { title, content });
      statusEl.textContent = `upload ok (#${data.id})`;
      document.getElementById("doc-content").value = "";
      await refreshDocs();
    } catch (err) {
      statusEl.textContent = `upload error: ${err.message}`;
    }
  });

  refreshDocsBtn.addEventListener("click", refreshDocs);

  chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const message = chatMsgEl.value;

    statusEl.textContent = "thinking...";
    try {
      const data = await api("/api/chat", "POST", { session_id: sessionId, message });
      sessionId = data.session_id || sessionId;
      sessionEl.textContent = sessionId;
      statusEl.textContent = "ok";
      assistantEl.textContent = data.assistant || "-";
      traceEl.textContent = JSON.stringify(data.tool_trace || [], null, 2);
      retrievedEl.textContent = JSON.stringify(data.retrieved || [], null, 2);
    } catch (err) {
      statusEl.textContent = `chat error: ${err.message}`;
      assistantEl.textContent = "-";
      traceEl.textContent = "[]";
      retrievedEl.textContent = "[]";
    }
  });

  clearChatBtn.addEventListener("click", () => {
    chatMsgEl.value = "";
    assistantEl.textContent = "-";
    traceEl.textContent = "[]";
    retrievedEl.textContent = "[]";
    statusEl.textContent = "idle";
  });

  refreshDocs();
})();
