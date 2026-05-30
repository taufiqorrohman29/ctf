(function () {
  const templateInput = document.getElementById("templateInput");
  const previewTarget = document.getElementById("previewTarget");
  const previewForm = document.getElementById("previewForm");
  const templateButtons = document.querySelectorAll("[data-template]");

  if (!templateInput || !previewTarget || !previewForm) {
    return;
  }

  async function renderPreview(templateName) {
    previewTarget.innerHTML = "<p class='muted'>Memuat preview template...</p>";

    try {
      const response = await fetch(`/api/voucher/preview?template=${encodeURIComponent(templateName)}`, {
        credentials: "include",
      });

      const body = await response.text();

      if (!response.ok) {
        previewTarget.innerHTML = `<pre>${body.replace(/[<>]/g, "")}</pre>`;
        return;
      }

      previewTarget.innerHTML = body;
    } catch (error) {
      previewTarget.innerHTML = "<p class='muted'>Preview gagal dimuat. Coba lagi.</p>";
    }
  }

  previewForm.addEventListener("submit", function (event) {
    event.preventDefault();
    const value = String(templateInput.value || "").trim();
    if (!value) {
      return;
    }
    renderPreview(value);
  });

  for (const button of templateButtons) {
    button.addEventListener("click", function () {
      const templateName = button.getAttribute("data-template");
      if (!templateName) {
        return;
      }
      templateInput.value = templateName;
      renderPreview(templateName);
    });
  }

  renderPreview(templateInput.value);
})();
