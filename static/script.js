const $ = id => document.getElementById(id);
const say = message => ($("status").textContent = message);
let latest = 0;
let voices = [];

function targetVoiceCode(code) {
  if (code === "zh-CN") return "zh-CN";
  return code;
}

function populateOutputVoices() {
  if (!$("outputVoice") || !$("target")) return;
  if (!("speechSynthesis" in window)) {
    $("outputVoice").disabled = true;
    return;
  }

  const previous = $("outputVoice").value;
  voices = speechSynthesis.getVoices();
  const code = targetVoiceCode($("target").value).toLowerCase();
  const matches = voices.filter(voice => voice.lang.toLowerCase().startsWith(code));
  $("outputVoice").replaceChildren();
  $("outputVoice").add(new Option("Automatic output voice", ""));

  matches.forEach(voice => {
    $("outputVoice").add(new Option(`${voice.name} — ${voice.lang}`, voice.name));
  });

  if (matches.some(voice => voice.name === previous)) {
    $("outputVoice").value = previous;
  }
}

if ("speechSynthesis" in window) {
  populateOutputVoices();
  speechSynthesis.addEventListener("voiceschanged", populateOutputVoices);
}

function clearOutput() {
  latest++;                       // ignore any reply that is still on its way
  if ("speechSynthesis" in window) speechSynthesis.cancel();
  $("output").value = "";
  $("go").disabled = false;
}

async function translate() {
  const text = $("input").value.trim();
  if (!text) return say("Enter some text to translate.");
  clearOutput();
  const id = latest;
  $("go").disabled = true;
  say("Translating...");
  try {
    const res = await fetch("/translate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, source: $("source").value, target: $("target").value })
    });
    const data = await res.json();
    if (id !== latest) return;
    if (!res.ok) throw new Error(data.error);
    $("output").value = data.translation;
    say("Translated.");
    speak(data.translation, $("target").value);
  } catch (err) {
    if (id === latest) say(err.message || "Translation failed. Try again.");
  } finally {
    if (id === latest) $("go").disabled = false;
  }
}

function speak(text, lang) {
  if (!text) return say("There is no text to read yet.");
  if (!("speechSynthesis" in window)) return say("This browser cannot read text aloud.");
  speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  const speechLang = lang === "zh-CN" ? "zh-CN" : lang;
  if (lang !== "auto") utterance.lang = speechLang;
  utterance.volume = Number($("volume").value) / 100;
  const selectedName = $("outputVoice").value;
  const selectedVoice = voices.find(voice => voice.name === selectedName);
  if (selectedVoice) utterance.voice = selectedVoice;
  speechSynthesis.speak(utterance);
}

const updateCount = () => ($("count").textContent = `${$("input").value.length} / 5000`);

$("go").onclick = translate;
$("input").oninput = () => { updateCount(); clearOutput(); say(""); };
$("input").onkeydown = e => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) translate(); };
$("source").onchange = () => { $("swap").disabled = $("source").value === "auto"; clearOutput(); say(""); };
$("target").onchange = () => { clearOutput(); populateOutputVoices(); say(""); };
$("speakIn").onclick = () => speak($("input").value, $("source").value);
$("speakOut").onclick = () => speak($("output").value, $("target").value);

$("swap").onclick = () => {
  const from = $("source").value, result = $("output").value;
  $("source").value = $("target").value;
  $("target").value = from;
  if (result) $("input").value = result;
  updateCount();
  clearOutput();
  say("");
};

$("copy").onclick = async () => {
  if (!$("output").value) return say("There is no translation to copy yet.");
  try {
    await navigator.clipboard.writeText($("output").value);
    say("Copied.");
  } catch {
    $("output").select();
    say("Press Ctrl+C to copy the selected text.");
  }
};
