// Backend API Configuration
const API_BASE_URL = "http://127.0.0.1:8000/api";

// Global App State
const state = {
    activeTab: 'text',
    serverOnline: false,
    modelMetrics: null
};

// Initialize App on DOM Load
document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    checkServerStatus();
    loadModelMetrics();
    // Periodically check status
    setInterval(checkServerStatus, 5000);
});

// Theme Management (Clean Light <-> Midnight OLED)
function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute("data-theme") || "clean-light";
    const newTheme = (currentTheme === "clean-light") ? "midnight-oled" : "clean-light";
    setTheme(newTheme);
}

function setTheme(themeName) {
    const theme = (themeName === "midnight-oled") ? "midnight-oled" : "clean-light";
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("veritas_theme", theme);
    
    const btnText = document.getElementById("theme-toggle-text");
    const btnIcon = document.getElementById("theme-toggle-icon");
    
    if (btnText && btnIcon) {
        if (theme === "clean-light") {
            btnIcon.textContent = "🌙";
            btnText.textContent = "Midnight OLED";
        } else {
            btnIcon.textContent = "☀️";
            btnText.textContent = "Clean Light";
        }
    }
}

function initTheme() {
    const savedTheme = localStorage.getItem("veritas_theme") || "clean-light";
    setTheme(savedTheme);
}

// 1. Switch Panel Tabs
function switchTab(tabId) {
    state.activeTab = tabId;
    
    // Toggle active classes on tab buttons
    document.querySelectorAll(".nav-item").forEach(btn => btn.classList.remove("active"));
    document.getElementById(`btn-tab-${tabId}`).classList.add("active");
    
    // Toggle active classes on panels
    document.querySelectorAll(".tab-panel").forEach(panel => panel.classList.remove("active"));
    document.getElementById(`panel-${tabId}`).classList.add("active");
    
    // Update titles in Header
    const titleEl = document.querySelector(".page-title h1");
    const subtitleEl = document.querySelector(".page-title p");
    
    if (tabId === 'text') {
        titleEl.textContent = "News Credibility Assessment";
        subtitleEl.textContent = "Cross-reference headlines, body text, and sources using machine learning.";
    } else if (tabId === 'url') {
        titleEl.textContent = "URL Credibility Scraper";
        subtitleEl.textContent = "Fetch news articles from the web, parse headlines, and evaluate domains.";
    } else if (tabId === 'model') {
        titleEl.textContent = "Model Training Workbench";
        subtitleEl.textContent = "Evaluate model matrices, train custom classifiers, and inspect terminal logs.";
        // Refresh metrics if needed
        loadModelMetrics();
    } else if (tabId === 'about') {
        titleEl.textContent = "About VERITAS";
        subtitleEl.textContent = "An AI-powered platform for detecting and evaluating potentially misleading news content.";
    }
}

// 2. Server Status Check
async function checkServerStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/status`);
        if (!response.ok) throw new Error("Server response negative");
        
        const data = await response.json();
        state.serverOnline = true;
        
        // Update Sidebar Badge
        const dot = document.getElementById("status-dot");
        const txt = document.getElementById("status-text");
        dot.className = "status-dot online";
        txt.textContent = "Server Online";
        
        // Update Model Badges
        const customBadge = document.getElementById("badge-custom-model");
        
        if (data.custom_model_trained) {
            customBadge.className = "badge";
            customBadge.textContent = "Custom PAC: Active";
        } else {
            customBadge.className = "badge badge-inactive";
            customBadge.textContent = "Custom PAC: Untrained";
        }
    } catch (error) {
        state.serverOnline = false;
        
        // Update Sidebar Badge to Offline
        const dot = document.getElementById("status-dot");
        const txt = document.getElementById("status-text");
        dot.className = "status-dot offline";
        txt.textContent = "Offline (Port 8000)";
        
        // Reset Model Badges
        const customBadge = document.getElementById("badge-custom-model");
        if (customBadge) {
            customBadge.className = "badge badge-inactive";
            customBadge.textContent = "Custom PAC: Offline";
        }
    }
}

// 3. Load Model Metrics from Backend
async function loadModelMetrics() {
    if (!state.serverOnline) return;
    try {
        const response = await fetch(`${API_BASE_URL}/metrics`);
        if (!response.ok) throw new Error();
        
        const data = await response.json();
        state.modelMetrics = data;
        
        // Update UI metrics
        document.getElementById("metric-accuracy").textContent = `${(data.accuracy * 100).toFixed(2)}%`;
        document.getElementById("metric-precision").textContent = `${(data.precision * 100).toFixed(2)}%`;
        document.getElementById("metric-recall").textContent = `${(data.recall * 100).toFixed(2)}%`;
        document.getElementById("metric-f1").textContent = `${(data.f1 * 100).toFixed(2)}%`;
        
        // Update confusion matrix values
        document.getElementById("cm-tn").textContent = data.confusion_matrix.tn;
        document.getElementById("cm-fp").textContent = data.confusion_matrix.fp;
        document.getElementById("cm-fn").textContent = data.confusion_matrix.fn;
        document.getElementById("cm-tp").textContent = data.confusion_matrix.tp;
        
        // Update record numbers
        document.getElementById("val-train-size").textContent = data.train_size;
        document.getElementById("val-test-size").textContent = data.test_size;
    } catch (error) {
        console.error("Failed to load model metrics", error);
    }
}

// Helper to update CSS dynamic gauges
function updateGauge(containerId, valueId, labelId, score) {
    const container = document.getElementById(containerId);
    const valueEl = document.getElementById(valueId);
    const labelEl = document.getElementById(labelId);
    
    const percentage = Math.round(score * 100);
    
    // Set colors based on trust thresholds
    let color = "#ff2a5f"; // FAKE (red)
    let label = "Unreliable";
    
    if (percentage >= 75) {
        color = "#05d9e8"; // REAL (teal)
        label = "Credible";
    } else if (percentage >= 45) {
        color = "#ffb703"; // MIXED (yellow)
        label = "Questionable";
    }
    
    // Animate conic-gradient
    container.style.setProperty('--gauge-percent', `${percentage}%`);
    container.style.setProperty('--gauge-color', color);
    
    // Update textual values
    valueEl.textContent = `${percentage}%`;
    valueEl.style.color = color;
    labelEl.textContent = label;
    labelEl.style.color = color;
}

// Helper to update mini score rows
function updateMiniScore(barId, predLabelId, probValueId, result) {
    const bar = document.getElementById(barId);
    const label = document.getElementById(predLabelId);
    const value = document.getElementById(probValueId);
    
    if (!bar || !label || !value || !result) return;
    
    if (result.error) {
        bar.style.width = "0%";
        label.textContent = "N/A";
        value.textContent = "Model Disabled";
        label.style.color = "var(--text-muted)";
        return;
    }
    
    const prob = result.real_probability;
    const pct = Math.round(prob * 100);
    
    bar.style.width = `${pct}%`;
    bar.style.backgroundColor = pct >= 50 ? "var(--color-real)" : "var(--color-fake)";
    
    label.textContent = result.prediction;
    label.style.color = result.prediction === 'REAL' ? "var(--color-real)" : "var(--color-fake)";
    value.textContent = `${pct}% Real`;
}

// Helper to render Final Verdict Card
function renderFinalVerdict(prefix, verdictInfo) {
    if (!verdictInfo) return;
    
    const confidenceEl = document.getElementById(`${prefix}-verdict-confidence`);
    const bannerEl = document.getElementById(`${prefix}-verdict-banner`);
    const iconEl = document.getElementById(`${prefix}-verdict-icon`);
    const titleEl = document.getElementById(`${prefix}-verdict-title`);
    const summaryEl = document.getElementById(`${prefix}-verdict-summary`);
    const gridEl = document.getElementById(`${prefix}-verdict-evidence-grid`);
    
    if (confidenceEl) confidenceEl.textContent = `${verdictInfo.confidence_score}% Confidence`;
    if (titleEl) titleEl.textContent = `VERDICT: ${verdictInfo.verdict_label}`;
    if (summaryEl) summaryEl.textContent = verdictInfo.summary;
    
    // Set banner styling & icon
    if (bannerEl) {
        bannerEl.className = "verdict-banner-box";
        if (verdictInfo.verdict === "REAL") {
            bannerEl.classList.add("verdict-real");
            if (iconEl) iconEl.textContent = "🛡️";
        } else if (verdictInfo.verdict === "FAKE") {
            bannerEl.classList.add("verdict-fake");
            if (iconEl) iconEl.textContent = "⚠️";
        } else {
            bannerEl.classList.add("verdict-mixed");
            if (iconEl) iconEl.textContent = "🔍";
        }
    }
    
    // Render evidence pills
    if (gridEl) {
        gridEl.innerHTML = "";
        if (verdictInfo.key_evidence && verdictInfo.key_evidence.length > 0) {
            verdictInfo.key_evidence.forEach(item => {
                const pill = document.createElement("div");
                let icon = "ℹ️";
                let pillClass = "neu";
                
                if (item.type === "positive") {
                    icon = "✓";
                    pillClass = "pos";
                } else if (item.type === "negative") {
                    icon = "⚠️";
                    pillClass = "neg";
                }
                
                pill.className = `evidence-pill ${pillClass}`;
                pill.innerHTML = `<span>${icon}</span> <span>${item.text}</span>`;
                gridEl.appendChild(pill);
            });
        }
    }
}

// 4. Run Text Analysis
async function runTextAnalysis() {
    const headline = document.getElementById("text-headline").value.trim();
    const body = document.getElementById("text-body").value.trim();
    
    if (!body) {
        alert("Please enter the article body text.");
        return;
    }
    
    // Show spinner & disable button
    const btn = document.getElementById("btn-analyze-text");
    const spinner = document.getElementById("spinner-text");
    btn.disabled = true;
    spinner.classList.remove("hidden");
    
    try {
        const response = await fetch(`${API_BASE_URL}/analyze`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text: body, title: headline })
        });
        
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || "Server error occurred during analysis.");
        }
        
        const data = await response.json();
        
        // Hide placeholder and reveal results
        document.getElementById("text-results-placeholder").classList.add("hidden");
        document.getElementById("text-results-content").classList.remove("hidden");
        
        // 0. Render Final Concluded Verdict Hero Card
        renderFinalVerdict("text", data.verdict_info);

        // 1. Update Composite Gauge
        updateGauge("text-gauge-fill", "text-gauge-value", "text-gauge-label", data.composite_credibility);
        
        // Explanation string
        const compPct = Math.round(data.composite_credibility * 100);
        let explanation = "";
        if (compPct >= 75) {
            explanation = `This article exhibits structural and semantic traits of high quality reporting. Both classifier models predict factual alignment, and the vocabulary diversity is solid.`;
        } else if (compPct >= 45) {
            explanation = `This article contains mixed signals. The formatting is relatively standard, but the ML classifiers show low confidence or conflicting results. Proceed with caution and verify facts.`;
        } else {
            explanation = `WARNING: High probability of fabrication or hyper-partisan bias. Stylistic diagnostics indicate heavy sensationalism, emotional bias, or clickbait structure.`;
        }
        document.getElementById("text-composite-desc").textContent = explanation;
        
        // 2. Update Mini Classifier card
        updateMiniScore("custom-score-progress", "custom-pred-label", "custom-prob-value", data.custom_ml);
        
        // 3. Update Stylistics Indicators
        const styl = data.stylistics;
        
        // Clickbait Headline
        const cb = styl.clickbait;
        document.getElementById("text-metric-clickbait").textContent = `${cb.score}% - ${cb.rating}`;
        const cbBar = document.getElementById("bar-clickbait");
        cbBar.style.width = `${cb.score}%`;
        cbBar.style.backgroundColor = cb.score > 50 ? "var(--color-fake)" : "var(--color-real)";
        
        // Capitalization
        const capsPct = Math.round(styl.caps_ratio * 100);
        document.getElementById("text-metric-caps").textContent = `${capsPct}% capitalized words`;
        const capsBar = document.getElementById("bar-caps");
        capsBar.style.width = `${capsPct}%`;
        capsBar.style.backgroundColor = capsPct > 15 ? "var(--color-fake)" : "var(--color-real)";
        
        // Punctuation Density
        const punc = styl.punctuation_density_per_k;
        document.getElementById("text-metric-punc").textContent = `${punc} marks / 1K chars`;
        const puncBar = document.getElementById("bar-punc");
        puncBar.style.width = `${Math.min(100, punc * 10)}%`; // Scaled for display
        puncBar.style.backgroundColor = punc > 4 ? "var(--color-fake)" : "var(--color-real)";
        
        // Lexical Diversity
        const divPct = Math.round(styl.lexical_diversity * 100);
        document.getElementById("text-metric-diversity").textContent = `${divPct}% unique words`;
        const divBar = document.getElementById("bar-diversity");
        divBar.style.width = `${divPct}%`;
        divBar.style.backgroundColor = divPct < 35 ? "var(--color-neutral)" : "var(--color-real)";
        
        // Sentiment Breakdown
        const sent = styl.sentiment;
        document.getElementById("text-sentiment-value").textContent = `${sent.sentiment} (Compound: ${sent.polarity})`;
        document.getElementById("text-readability-value").textContent = styl.readability.difficulty;
        
        // Handle sentiment bars
        const posWidth = Math.round(sent.positive * 100);
        const negWidth = Math.round(sent.negative * 100);
        const neuWidth = Math.max(10, 100 - posWidth - negWidth);
        
        document.getElementById("sent-pos").style.width = `${posWidth}%`;
        document.getElementById("sent-neu").style.width = `${neuWidth}%`;
        document.getElementById("sent-neg").style.width = `${negWidth}%`;
        
    } catch (error) {
        alert(`Analysis failed: ${error.message}. Is the API server running?`);
        console.error(error);
    } finally {
        btn.disabled = false;
        spinner.classList.add("hidden");
    }
}

// 5. Run URL Analysis & Scraping
async function runUrlAnalysis() {
    const url = document.getElementById("scrape-url").value.trim();
    
    if (!url) {
        alert("Please enter a valid news URL.");
        return;
    }
    
    const btn = document.getElementById("btn-scrape");
    const spinner = document.getElementById("spinner-url");
    btn.disabled = true;
    spinner.classList.remove("hidden");
    
    try {
        const response = await fetch(`${API_BASE_URL}/scrape`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ url: url })
        });
        
        if (!response.ok) {
            throw new Error("Server failed to parse URL.");
        }
        
        const data = await response.json();
        if (data.error) {
            throw new Error(data.error);
        }
        
        // Hide placeholder and reveal results
        document.getElementById("url-results-placeholder").classList.add("hidden");
        document.getElementById("url-results-content").classList.remove("hidden");
        
        // 0. Render Final Concluded Verdict Hero Card
        renderFinalVerdict("url", data.verdict_info);

        // 1. Set Metadata
        document.getElementById("meta-domain").textContent = data.metadata.domain;
        document.getElementById("meta-title").textContent = data.metadata.title;
        document.getElementById("meta-author").textContent = data.metadata.author || "Unknown";
        document.getElementById("meta-date").textContent = data.metadata.publish_date || "Unknown Date";
        
        const thumb = document.getElementById("meta-thumb");
        const thumbBox = document.getElementById("meta-thumb-box");
        if (data.metadata.image_url) {
            thumb.src = data.metadata.image_url;
            thumb.classList.remove("hidden");
            thumbBox.innerHTML = "";
            thumbBox.appendChild(thumb);
        } else {
            thumbBox.innerHTML = "📰";
        }
        
        // 2. Set Domain Credibility Database stats
        const dbInfo = data.domain_info;
        const categoryBadge = document.getElementById("domain-category-badge");
        categoryBadge.textContent = dbInfo.category;
        
        // Badge styling
        categoryBadge.className = "trust-indicator " + dbInfo.category.toLowerCase();
        
        document.getElementById("domain-trust-value").textContent = `${dbInfo.trust_score}%`;
        document.getElementById("domain-trust-value").style.color = dbInfo.trust_score >= 70 ? "var(--color-real)" : (dbInfo.trust_score >= 40 ? "var(--color-neutral)" : "var(--color-fake)");
        
        document.getElementById("domain-bias-value").textContent = dbInfo.bias;
        document.getElementById("domain-desc-text").textContent = dbInfo.description;
        
        // 3. Set Overall URL Trust Gauge
        updateGauge("url-gauge-fill", "url-gauge-value", "url-gauge-label", data.final_credibility);
        
        const finalPct = Math.round(data.final_credibility * 100);
        let urlExplanation = "";
        if (finalPct >= 75) {
            urlExplanation = `Highly verified. The publisher domain maintains clean factual integrity standards, and the article's linguistic analysis yields low bias signals.`;
        } else if (finalPct >= 45) {
            urlExplanation = `Moderate warning rating. Either the domain has partisan leanings or the article content incorporates loaded words and subjective reporting styles. Verify sources.`;
        } else {
            urlExplanation = `CRITICAL WARNING: The source domain is flagged as unreliable (e.g. conspiracy, satire, fake outlet) or the extracted content is strongly flagged by ML classifiers.`;
        }
        document.getElementById("url-composite-desc").textContent = urlExplanation;
        
    } catch (error) {
        alert(`URL Scraping failed: ${error.message}`);
        console.error(error);
    } finally {
        btn.disabled = false;
        spinner.classList.add("hidden");
    }
}

// 6. Trigger custom classifier retraining on the local CSV dataset
async function triggerModelTraining() {
    const btn = document.getElementById("btn-train-model");
    const spinner = document.getElementById("spinner-train");
    const consoleBox = document.getElementById("terminal-console");
    
    // Clear console & show logs
    consoleBox.innerHTML = "";
    logConsole("Initializing model training context...", "info");
    
    btn.disabled = true;
    spinner.classList.remove("hidden");
    
    try {
        logConsole("Fetching data from: data/fake_or_real_news.csv...", "info");
        logConsole("Building text pipeline (TF-IDF vector weights, n-grams)...", "info");
        
        const response = await fetch(`${API_BASE_URL}/train`, {
            method: "POST"
        });
        
        if (!response.ok) {
            throw new Error("Retraining endpoint threw an error.");
        }
        
        const data = await response.json();
        
        if (data.success) {
            logConsole("Parsing dataset labels (REAL, FAKE)...", "info");
            logConsole(`Found ${data.metrics.train_size} training items and ${data.metrics.test_size} evaluation items.`, "accent");
            logConsole("Training LogisticRegression classifier (max_iter=1000)...", "info");
            logConsole("Evaluating predictions on test split...", "info");
            
            // Log metrics
            const m = data.metrics;
            logConsole(`[EVAL] Model accuracy: ${(m.accuracy * 100).toFixed(2)}%`, "accent");
            logConsole(`[EVAL] Precision: ${(m.precision * 100).toFixed(2)}% | Recall: ${(m.recall * 100).toFixed(2)}% | F1: ${(m.f1 * 100).toFixed(2)}%`, "accent");
            logConsole("[EVAL] Confusion Matrix generated successfully.", "accent");
            
            logConsole("Serializing new model and vectorizer to pkl binaries...", "info");
            logConsole("✔ SYSTEM READY. Custom ML classifier updated.", "success");
            
            // Reload stats dynamically in UI
            loadModelMetrics();
            checkServerStatus();
        } else {
            throw new Error("Server failed to complete training cycle.");
        }
    } catch (error) {
        logConsole(`❌ Error: ${error.message}`, "danger");
        console.error(error);
    } finally {
        btn.disabled = false;
        spinner.classList.add("hidden");
    }
}

// Log prints inside terminal dashboard
function logConsole(message, type = "info") {
    const consoleBox = document.getElementById("terminal-console");
    const line = document.createElement("p");
    
    let colorClass = "text-muted";
    if (type === "success") colorClass = "console-line"; // Green
    if (type === "danger") colorClass = "text-danger"; // Red
    if (type === "accent") colorClass = "text-accent"; // Teal
    
    line.className = `console-line ${colorClass}`;
    line.textContent = `[${new Date().toLocaleTimeString()}] ${message}`;
    
    consoleBox.appendChild(line);
    // Scroll to bottom
    consoleBox.scrollTop = consoleBox.scrollHeight;
}
