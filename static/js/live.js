const startBtn = document.getElementById("start-btn");
const stopBtn = document.getElementById("stop-btn");
const videoFeed = document.getElementById("video-feed");
const placeholder = document.getElementById("placeholder");
const alertBanner = document.getElementById("alert-banner");
const alertText = document.getElementById("alert-text");

let pollTimer = null;

function setRiskBadge(level) {
    const badge = document.getElementById("risk-badge");
    badge.textContent = level || "UNKNOWN";
    badge.className = "badge";
    const map = {
        SAFE: "risk-safe", MODERATE: "risk-moderate",
        RISK: "risk-risk", CRITICAL: "risk-critical",
    };
    badge.classList.add(map[level] || "bg-secondary");
}

async function pollStatus() {
    try {
        const res = await fetch("/api/status");
        const data = await res.json();

        document.getElementById("score-value").textContent = data.score ?? "--";
        setRiskBadge(data.risk_level);
        document.getElementById("metric-ear").textContent = data.ear ?? "--";
        document.getElementById("metric-mar").textContent = data.mar ?? "--";
        document.getElementById("metric-pitch").textContent = data.pitch ?? "--";
        document.getElementById("metric-yaw").textContent = data.yaw ?? "--";
        document.getElementById("metric-blinks").textContent = data.blink_count ?? "--";
        document.getElementById("metric-yawns").textContent = data.yawn_count ?? "--";

        if (data.alarm) {
            alertBanner.classList.remove("d-none");
            alertText.textContent = "Drowsiness detected: " + (data.alerts || []).join(", ");
        } else {
            alertBanner.classList.add("d-none");
        }
    } catch (e) {
        console.error("status poll failed", e);
    }
}

startBtn.addEventListener("click", async () => {
    await fetch("/api/start_session", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ driver_name: "Driver" }),
    });
    videoFeed.src = "/video_feed?ts=" + Date.now();
    videoFeed.style.display = "block";
    placeholder.style.display = "none";
    startBtn.disabled = true;
    stopBtn.disabled = false;
    pollTimer = setInterval(pollStatus, 1000);
});

stopBtn.addEventListener("click", async () => {
    await fetch("/api/end_session", { method: "POST" });
    videoFeed.style.display = "none";
    videoFeed.src = "";
    placeholder.style.display = "block";
    startBtn.disabled = false;
    stopBtn.disabled = true;
    clearInterval(pollTimer);
    alertBanner.classList.add("d-none");
});
