(() => {
  const form = document.getElementById("run-form");
  const clearBtn = document.getElementById("clear-btn");
  const programInput = document.getElementById("program");

  const statusEl = document.getElementById("status");
  const outputEl = document.getElementById("output");
  const messageEl = document.getElementById("message");
  const flagEl = document.getElementById("flag");
  const opcodesEl = document.getElementById("opcodes");

  const setResult = ({ status = "-", output = "-", message = "-", flag = "-" }) => {
    statusEl.textContent = status;
    outputEl.textContent = output || "-";
    messageEl.textContent = message;
    flagEl.textContent = flag || "-";
  };

  const renderOpcodeList = () => {
    const vm = window.BEDUG_VM;
    if (!vm) {
      opcodesEl.textContent = "gagal memuat vm";
      return;
    }

    const keys = Object.keys(vm.OPCODES);
    opcodesEl.textContent = `${keys.join(" ")} ${vm.FINALIZE}`;
  };

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const program = programInput.value;

    const local = window.BEDUG_VM.simulateProgram(program);
    if (!local.ok) {
      setResult({
        status: "error",
        output: "-",
        message: `Local VM: ${local.message}`,
        flag: "-"
      });
      return;
    }

    try {
      const response = await fetch("/api/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ program })
      });

      const data = await response.json();
      if (!response.ok) {
        setResult({
          status: "error",
          output: local.result || "-",
          message: data.message || "request gagal",
          flag: "-"
        });
        return;
      }

      setResult({
        status: data.solved ? "solved" : "ok",
        output: data.result || "-",
        message: data.message || "-",
        flag: data.flag || "-"
      });
    } catch {
      setResult({
        status: "error",
        output: local.result || "-",
        message: "Network error",
        flag: "-"
      });
    }
  });

  clearBtn.addEventListener("click", () => {
    programInput.value = "";
    setResult({ status: "menunggu input", output: "-", message: "-", flag: "-" });
  });

  renderOpcodeList();
})();
