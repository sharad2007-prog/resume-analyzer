const form = document.getElementById("form");
const button = document.getElementById("btn");
const errorEl = document.getElementById("error");
const results = document.getElementById("results");
const fileInput = document.getElementById("resume");
const uploadZone = document.getElementById("upload-zone");

function fillChips(id, items) {
  const container = document.getElementById(id);
  container.replaceChildren();
  if (!items.length) {
    const empty = document.createElement("span");
    empty.className = "empty-state";
    empty.textContent = "No items detected";
    container.appendChild(empty);
    return;
  }
  items.forEach((item) => {
    const chip = document.createElement("span");
    chip.className = "chip";
    chip.textContent = item;
    container.appendChild(chip);
  });
}

function setMetric(id, value) {
  document.getElementById(id).textContent = `${value}%`;
  document.getElementById(`${id}-bar`).style.width = `${value}%`;
}

function showError(message) {
  errorEl.textContent = message;
  errorEl.hidden = false;
}

fileInput.addEventListener("change", () => {
  const file = fileInput.files[0];
  document.getElementById("file-title").textContent = file ? file.name : "Choose a PDF to upload";
  document.getElementById("file-subtitle").textContent = file
    ? `${(file.size / (1024 * 1024)).toFixed(2)} MB · Selected`
    : "or drop it here · PDF only";
});

["dragenter", "dragover"].forEach((eventName) => {
  uploadZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    uploadZone.classList.add("dragover");
  });
});
["dragleave", "drop"].forEach((eventName) => {
  uploadZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    uploadZone.classList.remove("dragover");
  });
});
uploadZone.addEventListener("drop", (event) => {
  const file = event.dataTransfer.files[0];
  if (!file) return;
  if (!file.name.toLowerCase().endsWith(".pdf")) {
    showError("Please drop a PDF file.");
    return;
  }
  const transfer = new DataTransfer();
  transfer.items.add(file);
  fileInput.files = transfer.files;
  fileInput.dispatchEvent(new Event("change"));
});

document.getElementById("jd").addEventListener("input", (event) => {
  document.getElementById("char-count").textContent = `${event.target.value.length} characters`;
});

document.getElementById("print-btn").addEventListener("click", () => window.print());

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorEl.hidden = true;
  results.hidden = true;

  const file = fileInput.files[0];
  const jobDescription = document.getElementById("jd").value.trim();
  if (!file || !file.name.toLowerCase().endsWith(".pdf")) {
    showError("Choose a PDF resume before analyzing.");
    return;
  }
  if (file.size > 5 * 1024 * 1024) {
    showError("Your PDF is larger than 5 MB. Choose a smaller file.");
    return;
  }
  if (jobDescription.length < 30) {
    showError("Paste a job description with at least 30 characters.");
    return;
  }

  button.disabled = true;
  button.querySelector("span").textContent = "Analyzing your resume...";
  try {
    const response = await fetch("/analyze", {
      method: "POST",
      body: new FormData(form),
    });
    const data = await response.json();
    if (!response.ok) {
      showError(data.error || "We couldn't analyze this resume.");
      return;
    }

    document.getElementById("score").textContent = data.score;
    document.getElementById("score-ring").style.setProperty("--score-angle", `${data.score * 3.6}deg`);
    document.getElementById("score-label").textContent =
      data.score >= 75 ? "Strong keyword overlap" : data.score >= 50 ? "Some relevant overlap" : "More tailoring recommended";
    document.getElementById("score-description").textContent =
      data.score >= 75 ? "Your resume contains many of the detected role requirements." :
      data.score >= 50 ? "There is some overlap. Review the missing skills and wording." :
      "Use the skill gap report to decide what to improve next.";
    setMetric("coverage", data.coverage);
    setMetric("similarity", data.similarity);

    fillChips("matched", data.matched);
    fillChips("missing", data.missing);
    fillChips("extra", data.extra);
    document.getElementById("matched-count").textContent = data.matched.length;
    document.getElementById("missing-count").textContent = data.missing.length;
    document.getElementById("extra-count").textContent = data.extra.length;
    document.getElementById("score-note").textContent = data.score_note;

    const tips = document.getElementById("tips");
    tips.replaceChildren();
    data.tips.forEach((tip) => {
      const item = document.createElement("li");
      item.textContent = tip;
      tips.appendChild(item);
    });

    results.hidden = false;
    results.scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (_error) {
    showError("Could not reach the server. Check your connection and try again.");
  } finally {
    button.disabled = false;
    button.querySelector("span").textContent = "Analyze my match";
  }
});
