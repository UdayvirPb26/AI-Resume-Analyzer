const form = document.getElementById("analyzeForm");
const analyzeBtn = document.getElementById("analyzeBtn");
const emptyState = document.getElementById("emptyState");
const loader = document.getElementById("loader");
const results = document.getElementById("results");
const downloadBtn = document.getElementById("downloadBtn");

let latestReport = null;

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const formData = new FormData(form);

    showLoader();

    try {
        const response = await fetch("/analyze", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong.");
        }

        latestReport = data;
        renderResults(data);
    } catch (error) {
        alert(error.message);
        hideLoader();
    }
});

downloadBtn.addEventListener("click", () => {
    if (!latestReport) return;

    const blob = new Blob([JSON.stringify(latestReport, null, 2)], {
        type: "application/json"
    });

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "resume_analysis_report.json";
    link.click();
    URL.revokeObjectURL(url);
});

function showLoader() {
    emptyState.classList.add("hidden");
    results.classList.add("hidden");
    loader.classList.remove("hidden");
    analyzeBtn.disabled = true;
    analyzeBtn.textContent = "Analyzing...";
}

function hideLoader() {
    loader.classList.add("hidden");
    analyzeBtn.disabled = false;
    analyzeBtn.textContent = "Analyze Resume";
}

function renderResults(data) {
    hideLoader();
    results.classList.remove("hidden");
    downloadBtn.disabled = false;

    document.getElementById("atsScore").textContent = data.ats_score;
    document.getElementById("wordCount").textContent = data.word_count;
    document.getElementById("missingCount").textContent = data.missing_sections.length;
    document.getElementById("quickSummary").textContent = data.quick_summary;

    const jobMatch = data.job_match.score;
    document.getElementById("jobMatch").textContent = jobMatch === null ? "N/A" : `${jobMatch}%`;

    const scoreCircle = document.querySelector(".score-circle");
    const degrees = Math.round((data.ats_score / 100) * 360);
    scoreCircle.style.background = `conic-gradient(var(--accent) ${degrees}deg, rgba(255,255,255,0.10) ${degrees}deg)`;

    renderSkills(data.detected_skills);
    renderList("strengthsList", data.strengths);
    renderList("suggestionsList", data.suggestions);
    renderMissingKeywords(data.job_match.missing_keywords);
}

function renderSkills(skillMap) {
    const container = document.getElementById("skillsContainer");
    container.innerHTML = "";

    let hasSkills = false;

    Object.entries(skillMap).forEach(([category, skills]) => {
        skills.forEach(skill => {
            hasSkills = true;
            const tag = document.createElement("span");
            tag.className = "tag";
            tag.textContent = `${category}: ${skill}`;
            container.appendChild(tag);
        });
    });

    if (!hasSkills) {
        container.innerHTML = `<span class="tag missing">No strong technical skills detected</span>`;
    }
}

function renderList(elementId, items) {
    const list = document.getElementById(elementId);
    list.innerHTML = "";

    items.forEach(item => {
        const li = document.createElement("li");
        li.textContent = item;
        list.appendChild(li);
    });
}

function renderMissingKeywords(keywords) {
    const container = document.getElementById("missingKeywords");
    container.innerHTML = "";

    if (!keywords || keywords.length === 0) {
        container.innerHTML = `<span class="tag">No missing keywords or job description not provided</span>`;
        return;
    }

    keywords.slice(0, 18).forEach(keyword => {
        const tag = document.createElement("span");
        tag.className = "tag missing";
        tag.textContent = keyword;
        container.appendChild(tag);
    });
}
