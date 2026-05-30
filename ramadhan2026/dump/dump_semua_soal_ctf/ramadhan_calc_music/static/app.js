const screenEl = document.getElementById("screen");
const formulaEl = document.getElementById("formula");
const keypad = document.querySelector(".keypad");
const musicToggleEl = document.getElementById("music-toggle");
const musicStatusEl = document.getElementById("music-status");
const musicEl = document.getElementById("bg-music");

let expr = "";

function render() {
  formulaEl.textContent = expr || "0";
  screenEl.textContent = expr || "0";
}

function setScreenMessage(message) {
  screenEl.textContent = message;
  screenEl.classList.remove("flash-error");
  void screenEl.offsetWidth;
  screenEl.classList.add("flash-error");
}

function appendValue(value) {
  if (expr.length >= 96) {
    setScreenMessage("batas karakter");
    return;
  }

  const operators = "+-*/%";
  const last = expr.slice(-1);

  if (operators.includes(value) && (!expr || operators.includes(last))) {
    return;
  }

  if (value === ".") {
    const chunk = expr.split(/[+\-*/%()]/).pop() || "";
    if (chunk.includes(".")) {
      return;
    }
  }

  expr += value;
  render();
}

async function evaluateExpr() {
  if (!expr) {
    return;
  }

  try {
    const res = await fetch("/api/eval", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ expr }),
    });
    const data = await res.json();

    if (!res.ok || data.status !== "ok") {
      setScreenMessage(data.message || "error");
      return;
    }

    formulaEl.textContent = `${expr} =`;
    expr = String(data.result);
    screenEl.textContent = expr;
  } catch (err) {
    setScreenMessage("server error");
  }
}

function clearAll() {
  expr = "";
  render();
}

function deleteOne() {
  if (!expr) {
    return;
  }
  expr = expr.slice(0, -1);
  render();
}

keypad.addEventListener("click", (event) => {
  const target = event.target;
  if (!(target instanceof HTMLButtonElement)) {
    return;
  }

  const { action, value } = target.dataset;
  if (action === "clear") {
    clearAll();
    return;
  }
  if (action === "delete") {
    deleteOne();
    return;
  }
  if (action === "equal") {
    evaluateExpr();
    return;
  }
  if (value) {
    appendValue(value);
  }
});

window.addEventListener("keydown", (event) => {
  if (event.key === "Enter") {
    event.preventDefault();
    evaluateExpr();
    return;
  }

  if (event.key === "Backspace") {
    deleteOne();
    return;
  }

  if (event.key.toLowerCase() === "c") {
    clearAll();
    return;
  }

  if ("0123456789+-*/%().".includes(event.key)) {
    appendValue(event.key);
  }
});

musicToggleEl.addEventListener("click", async () => {
  if (musicEl.paused) {
    try {
      await musicEl.play();
      musicToggleEl.textContent = "Pause Music";
      musicToggleEl.classList.add("is-playing");
      musicToggleEl.setAttribute("aria-pressed", "true");
      musicStatusEl.textContent = "musik hidup";
    } catch (err) {
      musicStatusEl.textContent = "gagal memutar musik";
    }
    return;
  }

  musicEl.pause();
  musicToggleEl.textContent = "Play Music";
  musicToggleEl.classList.remove("is-playing");
  musicToggleEl.setAttribute("aria-pressed", "false");
  musicStatusEl.textContent = "musik mati";
});

musicEl.addEventListener("ended", () => {
  musicToggleEl.textContent = "Play Music";
  musicToggleEl.classList.remove("is-playing");
  musicToggleEl.setAttribute("aria-pressed", "false");
  musicStatusEl.textContent = "musik selesai";
});

render();
