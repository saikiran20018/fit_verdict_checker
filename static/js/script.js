const SAMPLE_RESUME = `React
JavaScript
TypeScript
Redux
HTML
CSS`;

const SAMPLE_JD = `React
TypeScript
Redux
AWS
Docker`;

const resumeEl = document.getElementById("resume");
const jdEl = document.getElementById("jd");
const analyzeBtn = document.getElementById("analyzeBtn");
const sampleBtn = document.getElementById("sampleBtn");
const errorBox = document.getElementById("errorBox");
const results = document.getElementById("results");
const verdictBadge = document.getElementById("verdictBadge");
const reasonsList = document.getElementById("reasonsList");

sampleBtn.addEventListener("click", () => {
  resumeEl.value = SAMPLE_RESUME;
  jdEl.value = SAMPLE_JD;
  hideError();
  results.classList.add("hidden");
});

analyzeBtn.addEventListener("click", getVerdict);

async function getVerdict() {
  const resume_text = resumeEl.value.trim();
  const jd_text = jdEl.value.trim();

  if (!resume_text || !jd_text) {
    showError("Paste both the resume and the job description first.");
    return;
  }

  hideError();
  setLoading(true);
  results.classList.add("hidden");

  try {
    const response = await fetch("/api/verdict/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ resume_text, jd_text }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Verdict generation failed.");
    }

    renderResult(data);
  } catch (err) {
    showError(err.message || "Something went wrong. Please try again.");
  } finally {
    setLoading(false);
  }
}

function renderResult(data) {
  const { verdict, reasons } = data;
  const cssClass = "verdict-" + verdict.replace(/\s+/g, "-");

  verdictBadge.textContent = `Verdict: ${verdict}`;
  verdictBadge.className = `verdict-badge ${cssClass}`;

  reasonsList.innerHTML = reasons.map((r) => `<li>${escapeHtml(r)}</li>`).join("");

  results.classList.remove("hidden");
}

function escapeHtml(str) {
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function setLoading(isLoading) {
  analyzeBtn.disabled = isLoading;
  analyzeBtn.textContent = isLoading ? "Analyzing…" : "Get verdict";
}

function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}

function hideError() {
  errorBox.textContent = "";
  errorBox.classList.add("hidden");
}
