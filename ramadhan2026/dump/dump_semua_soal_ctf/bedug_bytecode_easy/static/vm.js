/*
  Bedug Bytecode VM
  Catatan: file ini sengaja mudah dibaca untuk challenge easy.
*/

const OPCODES = Object.freeze({
  "🥁": "B",
  "🕋": "E",
  "🌙": "D",
  "🍯": "U",
  "📿": "G",
  "⚡": "_",
  "🔥": "A",
  "🌟": "C",
  "🎯": "O",
  "🧿": "R",
  "🪙": "1",
  "🪔": "4",
  "🧾": "7"
});

const FINALIZE = "✅";
const TARGET = "BEDUG_GACOR_1447";

function simulateProgram(program) {
  const cleaned = [...(program || "")].filter((ch) => !/\s/.test(ch));
  if (!cleaned.length) {
    return { ok: false, message: "Program kosong." };
  }

  const finalizeIdx = cleaned.indexOf(FINALIZE);
  if (finalizeIdx === -1) {
    return { ok: false, message: "Program harus diakhiri ✅." };
  }

  if (finalizeIdx !== cleaned.length - 1) {
    return { ok: false, message: "Opcode ✅ harus di akhir." };
  }

  let out = "";
  for (const op of cleaned.slice(0, -1)) {
    if (!(op in OPCODES)) {
      return { ok: false, message: `Opcode tidak dikenal: ${op}` };
    }
    out += OPCODES[op];
  }

  return {
    ok: true,
    result: out,
    solved: out === TARGET
  };
}

window.BEDUG_VM = {
  OPCODES,
  FINALIZE,
  TARGET,
  simulateProgram
};
