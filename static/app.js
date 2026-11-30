let historyChart = null;
let forecastChart = null;

const stateSelect = document.getElementById("stateSelect");
const targetDateInput = document.getElementById("targetDate");
const forecastForm = document.getElementById("forecastForm");

const forecastButton = document.getElementById("forecastButton");
const buttonText = forecastButton.querySelector(".button-text");
const buttonLoader = forecastButton.querySelector(".button-loader");

const alertBox = document.getElementById("alertBox");

const demandValue = document.getElementById("demandValue");
const valueLabel = document.getElementById("valueLabel");
const demandSubtext = document.getElementById("demandSubtext");

const horizonValue = document.getElementById("horizonValue");
const horizonSubtext = document.getElementById("horizonSubtext");

const modelValue = document.getElementById("modelValue");
const modelSubtext = document.getElementById("modelSubtext");

const latestActualValue = document.getElementById("latestActualValue");
const latestActualDate = document.getElementById("latestActualDate");

const infoState = document.getElementById("infoState");
const infoTargetDate = document.getElementById("infoTargetDate");
const infoMethod = document.getElementById("infoMethod");
const infoFeatures = document.getElementById("infoFeatures");

const historyTableBody = document.getElementById("historyTableBody");


/* ============================================================
   FORMATTERS
   ============================================================ */

function formatMW(value) {
    if (value === null || value === undefined || Number.isNaN(Number(value))) {
        return "—";
    }

    return `${Number(value).toLocaleString("en-IN", {
        maximumFractionDigits: 0
    })} MW`;
}


function formatDate(dateString) {
    if (!dateString) {
        return "—";
    }

    const date = new Date(`${dateString}T00:00:00`);

    return date.toLocaleDateString("en-IN", {
        day: "2-digit",
        month: "short",
        year: "numeric"
    });
}


function showAlert(message, type = "error") {
    alertBox.textContent = message;
    alertBox.className = `alert-box ${type}`;
}


function hideAlert() {
    alertBox.className = "alert-box hidden";
}


function setLoading(loading) {

    forecastButton.disabled = loading;

    if (loading) {
        buttonText.hidden = true;
        buttonLoader.hidden = false;
    } else {
        buttonText.hidden = false;
        buttonLoader.hidden = true;
    }
}


/* ============================================================
   API
   ============================================================ */

async function getJSON(url, options = {}) {

    const response = await fetch(url, options);

    let data = null;

    try {
        data = await response.json();
    } catch (error) {
        throw new Error(`Server returned HTTP ${response.status}.`);
    }

    if (!response.ok) {

        const message =
            data?.error ||
            data?.message ||
            `Request failed with HTTP ${response.status}.`;

        throw new Error(message);
    }

    return data;
}


/* ============================================================
   LOAD STATES
   ============================================================ */

async function loadStates() {

    try {

        const data = await getJSON("/api/states");

        stateSelect.innerHTML = "";

        data.states.forEach((state) => {

            const option = document.createElement("option");

            option.value = state;
            option.textContent = state;

            stateSelect.appendChild(option);
        });

        stateSelect.value = "Maharashtra";

        await loadHistory();

    } catch (error) {

        stateSelect.innerHTML =
            '<option value="">Unable to load states</option>';

        showAlert(error.message);

    }
}


/* ============================================================
   LOAD HISTORY AND METADATA
   ============================================================ */

let historyRequestId = 0;

async function loadHistory() {

    const state = stateSelect.value;
    const requestId = ++historyRequestId;

    targetDateInput.value = "";
    targetDateInput.disabled = true;
    targetDateInput.removeAttribute("min");
    targetDateInput.removeAttribute("max");

    if (!state) {
        return;
    }

    try {

        const [data, metadata] = await Promise.all([

            getJSON(
                `/api/history?state=${encodeURIComponent(state)}&days=90`
            ),

            getJSON(
                `/api/metadata?state=${encodeURIComponent(state)}`
            )

        ]);

        if (requestId !== historyRequestId) {
            return;
        }

        renderHistoryChart(data.history);
        renderHistoryTable(data.history);

        // Set dynamic date restrictions
        targetDateInput.min =
            metadata.earliest_actual_date;

        targetDateInput.max =
            metadata.max_forecast_date;

        // Default to one day after the latest actual date
        targetDateInput.value = addDays(
            metadata.latest_actual_date,
            1
        );

        targetDateInput.disabled = false;

    } catch (error) {

        if (requestId !== historyRequestId) {
            return;
        }

        renderHistoryTable([]);
        showAlert(error.message);

    }
}


/* ============================================================
   DATE HELPERS
   ============================================================ */

function addDays(dateString, days) {

    const date = new Date(`${dateString}T00:00:00Z`);

    date.setUTCDate(date.getUTCDate() + days);

    return date.toISOString().slice(0, 10);
}


/* ============================================================
   HISTORY TABLE
   ============================================================ */

function renderHistoryTable(history) {

    if (!history || history.length === 0) {

        historyTableBody.innerHTML = `
            <tr>
                <td colspan="2" class="empty-state">
                    No historical observations available.
                </td>
            </tr>
        `;

        return;
    }

    const recent = history.slice(-10).reverse();

    historyTableBody.innerHTML = recent.map((row) => `
        <tr>
            <td>${formatDate(row.date)}</td>
            <td>${formatMW(row.demand_mw)}</td>
        </tr>
    `).join("");
}


/* ============================================================
   HISTORY CHART
   ============================================================ */

function renderHistoryChart(history) {

    const labels = history.map((row) => formatDate(row.date));
    const values = history.map((row) => row.demand_mw);

    const ctx = document
        .getElementById("historyChart")
        .getContext("2d");

    if (historyChart) {
        historyChart.destroy();
    }

    const gradient =
        ctx.createLinearGradient(0, 0, 0, 320);

    gradient.addColorStop(0, "rgba(94, 200, 255, 0.25)");
    gradient.addColorStop(1, "rgba(94, 200, 255, 0.01)");

    historyChart = new Chart(ctx, {

        type: "line",

        data: {

            labels,

            datasets: [{
                label: "Demand",
                data: values,
                borderColor: "#5ec8ff",
                backgroundColor: gradient,
                fill: true,
                tension: 0.3,
                borderWidth: 2,
                pointRadius: 0,
                pointHoverRadius: 4
            }]

        },

        options: {

            responsive: true,
            maintainAspectRatio: false,

            interaction: {
                intersect: false,
                mode: "index"
            },

            plugins: {

                legend: {
                    display: false
                },

                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return ` ${formatMW(context.raw)}`;
                        }
                    }
                }
            },

            scales: {

                x: {
                    ticks: {
                        color: "#728196",
                        maxTicksLimit: 7
                    },

                    grid: {
                        color: "rgba(255,255,255,0.04)"
                    }
                },

                y: {
                    ticks: {
                        color: "#728196",

                        callback: function(value) {
                            return `${Number(value).toLocaleString("en-IN")}`;
                        }
                    },

                    grid: {
                        color: "rgba(255,255,255,0.05)"
                    }
                }

            }
        }
    });
}


/* ============================================================
   FORECAST CHART
   ============================================================ */

function renderForecastChart(history, targetDate, targetValue, status) {

    const recent =
        history.slice(-30);

    const labels =
        recent.map((row) => row.date);

    const actualValues =
        recent.map((row) => row.demand_mw);

    /*
     * The second dataset connects the latest actual point
     * directly to the requested target point.
     *
     * This intentionally does NOT invent intermediate daily
     * forecasts because the production system uses direct
     * horizon-specific models.
     */

    const forecastLabels = [
        ...labels,
        targetDate
    ];

    const forecastPath = [
        ...Array(recent.length - 1).fill(null),
        recent[recent.length - 1]?.demand_mw ?? null,
        targetValue
    ];

    const ctx = document
        .getElementById("forecastChart")
        .getContext("2d");

    if (forecastChart) {
        forecastChart.destroy();
    }

    forecastChart = new Chart(ctx, {

        type: "line",

        data: {

            labels: forecastLabels,

            datasets: [

                {
                    label: "Actual demand",
                    data: [
                        ...actualValues,
                        null
                    ],
                    borderColor: "#7c6cff",
                    backgroundColor: "transparent",
                    tension: 0.28,
                    borderWidth: 2,
                    pointRadius: 0,
                    pointHoverRadius: 4
                },

                {
                    label:
                        status === "actual"
                            ? "Selected actual"
                            : "Direct forecast",

                    data: forecastPath,

                    borderColor: status === "actual"
                        ? "#36d39a"
                        : "#5ec8ff",

                    backgroundColor:
                        status === "actual"
                            ? "#36d39a"
                            : "#5ec8ff",

                    borderDash: status === "actual"
                        ? []
                        : [7, 6],

                    tension: 0.12,
                    borderWidth: 2,
                    pointRadius: function(context) {
                        return context.dataIndex === forecastPath.length - 1
                            ? 6
                            : 0;
                    },

                    pointHoverRadius: 7
                }

            ]

        },

        options: {

            responsive: true,
            maintainAspectRatio: false,

            interaction: {
                intersect: false,
                mode: "index"
            },

            plugins: {

                legend: {
                    labels: {
                        color: "#aab7c8",
                        boxWidth: 12
                    }
                },

                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return ` ${context.dataset.label}: ${formatMW(context.raw)}`;
                        }
                    }
                }
            },

            scales: {

                x: {
                    ticks: {
                        color: "#728196",
                        maxTicksLimit: 7
                    },

                    grid: {
                        color: "rgba(255,255,255,0.04)"
                    }
                },

                y: {
                    ticks: {
                        color: "#728196",

                        callback: function(value) {
                            return `${Number(value).toLocaleString("en-IN")}`;
                        }
                    },

                    grid: {
                        color: "rgba(255,255,255,0.05)"
                    }
                }

            }
        }
    });
}


/* ============================================================
   APPLY FORECAST RESULT
   ============================================================ */

function applyForecastResult(result, history) {

    const isActual =
        result.status === "actual";

    valueLabel.textContent =
        isActual
            ? "ACTUAL DEMAND"
            : "FORECAST DEMAND";

    demandValue.textContent =
        formatMW(result.value_mw);

    demandSubtext.textContent =
        isActual
            ? `Observed on ${formatDate(result.target_date)}`
            : `Target: ${formatDate(result.target_date)}`;


    horizonValue.textContent =
        isActual
            ? "0"
            : result.horizon_days;

    horizonSubtext.textContent =
        isActual
            ? "historical date"
            : "days ahead";


    modelValue.textContent =
        isActual
            ? "Observed"
            : result.method;

    modelSubtext.textContent =
        isActual
            ? "Recorded demand"
            : `${result.model_features}-feature model`;


    latestActualValue.textContent =
        formatMW(result.latest_actual_value_mw);

    latestActualDate.textContent =
        `As of ${formatDate(result.latest_actual_date)}`;


    infoState.textContent =
        result.state;

    infoTargetDate.textContent =
        formatDate(result.target_date);

    infoMethod.textContent =
        isActual
            ? "Observed"
            : result.method;

    infoFeatures.textContent =
        isActual
            ? "—"
            : `${result.model_features} features`;


    renderForecastChart(
        history,
        result.target_date,
        result.value_mw,
        result.status
    );


    showAlert(
        isActual
            ? "The requested date has an observed actual demand value."
            : `Direct ${result.horizon_days}-day forecast generated using the ${result.method} model.`,
        "success"
    );
}


/* ============================================================
   FORECAST REQUEST
   ============================================================ */

async function generateForecast() {

    const state =
        stateSelect.value;

    const targetDate =
        targetDateInput.value;

    if (!state || !targetDate) {

        showAlert(
            "Please select a state and target date."
        );

        return;
    }

// Validate metadata availability
if (
    targetDateInput.disabled ||
    !targetDateInput.min ||
    !targetDateInput.max
) {
    showAlert(
        "Date range is unavailable. Please select the state again."
    );
    return;
}

// Validate minimum date
if (targetDate < targetDateInput.min) {
    showAlert(
        `Earliest available date is ${formatDate(targetDateInput.min)}.`
    );
    return;
}

// Validate maximum date
if (targetDate > targetDateInput.max) {
    showAlert(
        `Maximum supported forecast date is ${formatDate(targetDateInput.max)}.`
    );
    return;
}

    setLoading(true);
    hideAlert();

    try {

        const result = await getJSON(
            "/api/forecast",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    state: state,
                    target_date: targetDate
                })
            }
        );


        const historyData = await getJSON(
            `/api/history?state=${encodeURIComponent(state)}&days=90`
        );


        applyForecastResult(
            result,
            historyData.history
        );

    } catch (error) {

        showAlert(error.message);

    } finally {

        setLoading(false);
    }
}


/* ============================================================
   EVENTS
   ============================================================ */

stateSelect.addEventListener(
    "change",
    async function() {

        hideAlert();

        await loadHistory();

        /*
         * Clear the previous result when the user changes state.
         */
        demandValue.textContent = "—";
        horizonValue.textContent = "—";
        modelValue.textContent = "—";

    }
);


forecastForm.addEventListener(
    "submit",
    async function(event) {

        event.preventDefault();

        await generateForecast();

    }
);


/* ============================================================
   INITIALIZE
   ============================================================ */

(async function initialize() {

    await loadStates();

})();
