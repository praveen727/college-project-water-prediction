let chart;

function destroyChart() {
    if (chart) chart.destroy();
}

/* ---------- Trend ---------- */
async function loadTrend() {
    destroyChart();

    const res = await fetch("/api/past");
    const data = await res.json();

    chart = new Chart(document.getElementById("chart"), {
        type: "line",
        data: {
            labels: data.map((_, i) => i),
            datasets: [{
                label: "Historical Trend",
                data: data
            }]
        }
    });
}

/* ---------- Monthly Summary ---------- */
async function loadMonthly() {
    destroyChart();

    const months = document.getElementById("monthsInput")?.value || 12;

    const res = await fetch(`/api/past_monthly?months=${months}`);
    const data = await res.json();

    chart = new Chart(document.getElementById("chart"), {
        type: "bar",
        data: {
            labels: data.labels,
            datasets: [{
                label: "Monthly Usage",
                data: data.values
            }]
        }
    });
}

/* ---------- Forecast ---------- */
async function loadForecast() {
    destroyChart();

    const days = document.getElementById("daysInput")?.value || 30;

    const res = await fetch(`/api/forecast?days=${days}`);
    const data = await res.json();

    chart = new Chart(document.getElementById("chart"), {
        type: "line",
        data: {
            labels: data.map((_, i) => "Day " + (i + 1)),
            datasets: [{
                label: "Forecast",
                data: data
            }]
        }
    });
}

/* ---------- Month View ---------- */
async function loadSelectedMonth() {
    destroyChart();

    const month = document.getElementById("monthSelect").value;

    const res = await fetch(`/api/month_data?month=${month}`);
    const data = await res.json();

    // Format labels like "01 Jul"
    const formattedLabels = data.labels.map(day => {
        const date = new Date(`${month}-${day}`);
        return date.toLocaleDateString('en-GB', {
            day: '2-digit',
            month: 'short'
        });
    });

    chart = new Chart(document.getElementById("chart"), {
        type: "line",
        data: {
            labels: formattedLabels,
            datasets: [{
                label: `Usage for ${month}`,
                data: data.values,
                tension: 0.3
            }]
        },
        options: {
            responsive: true,
            plugins: {
                tooltip: {
                    callbacks: {
                        title: (context) => {
                            const idx = context[0].dataIndex;
                            return formattedLabels[idx];
                        }
                    }
                }
            }
        }
    });
}

/* ---------- Compare Months ---------- */
async function compareMonths() {
    destroyChart();

    const m1 = document.getElementById("compare1").value;
    const m2 = document.getElementById("compare2").value;

    const res = await fetch(`/api/month_compare?m1=${m1}&m2=${m2}`);
    const data = await res.json();

    chart = new Chart(document.getElementById("chart"), {
        type: "line",
        data: {
            labels: data.labels,
            datasets: [
                { label: data.m1, data: data.values1 },
                { label: data.m2, data: data.values2 }
            ]
        }
    });
}

/* ---------- Metrics ---------- */
async function loadMetrics() {
    const res = await fetch("/api/metrics");
    const m = await res.json();

    document.getElementById("metrics").innerHTML = `
        <h3>Model Metrics</h3>
        Accuracy: ${m.accuracy}% <br>
        RMSE: ${m.rmse} <br>
        MAE: ${m.mae} <br>
        ${m.formula}
    `;
}