async function loadSummary() {
    const res = await fetch("/api/summary");
    const data = await res.json();
    document.getElementById("stat-sessions").textContent = data.total_sessions ?? 0;
    document.getElementById("stat-blinks").textContent = data.total_blinks ?? 0;
    document.getElementById("stat-yawns").textContent = data.total_yawns ?? 0;
    document.getElementById("stat-avg-score").textContent =
        data.avg_score ? Number(data.avg_score).toFixed(1) : "--";
}

async function loadScoreChart() {
    const latestRes = await fetch("/api/latest_session");
    const latest = await latestRes.json();
    if (!latest.id) return;

    const res = await fetch(`/api/history/${latest.id}`);
    const data = await res.json();
    const labels = data.score_history.map((p) => (p.timestamp.split("T")[1] || "").slice(0, 8));
    const scores = data.score_history.map((p) => p.score);

    const ctx = document.getElementById("scoreChart");
    new Chart(ctx, {
        type: "line",
        data: {
            labels,
            datasets: [{
                label: "Driver Score",
                data: scores,
                borderColor: "#0d6efd",
                tension: 0.3,
                fill: false,
            }],
        },
        options: { scales: { y: { min: 0, max: 100 } } },
    });
}

loadSummary();
loadScoreChart();
