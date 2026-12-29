
document.addEventListener("DOMContentLoaded", function () {
    // Stop safely if Chart.js did not load.
    if (typeof Chart === "undefined") {
        console.error("Chart.js could not be loaded.");
        return;
    }

    // Common chart settings.
    Chart.defaults.font.family = "Arial, sans-serif";
    Chart.defaults.color = "#64748b";

    function readArray(canvas, attribute) {
        try {
            return JSON.parse(canvas.dataset[attribute] || "[]");
        } catch (error) {
            console.error("Invalid chart data:", error);
            return [];
        }
    }

    // =====================================
    // 1. APPLICATION STATUS DOUGHNUT CHART
    // =====================================

    const statusCanvas = document.getElementById("statusChart");

    if (statusCanvas) {
        const labels = readArray(statusCanvas, "labels");
        const values = readArray(statusCanvas, "values");

        if (labels.length > 0 && values.length > 0) {
            new Chart(statusCanvas, {
                type: "doughnut",

                data: {
                    labels: labels,
                    datasets: [{
                        data: values,
                        backgroundColor: [
                            "#3b82f6",
                            "#22c55e",
                            "#ef4444",
                            "#f97316",
                            "#8b5cf6",
                            "#06b6d4",
                            "#eab308"
                        ],
                        borderWidth: 2,
                        borderColor: "#ffffff"
                    }]
                },

                options: {
                    responsive: true,
                    maintainAspectRatio: false,

                    plugins: {
                        legend: {
                            position: "bottom"
                        },

                        tooltip: {
                            callbacks: {
                                label: function (context) {
                                    return context.label + ": " + context.raw;
                                }
                            }
                        }
                    }
                }
            });
        } else {
            statusCanvas.parentElement.innerHTML =
                '<p class="analytics-empty">No application data available yet.</p>';
        }
    }

    // =====================================
    // 2. WARD WORKLOAD BAR CHART
    // =====================================

    const wardCanvas = document.getElementById("wardChart");

    if (wardCanvas) {
        const labels = readArray(wardCanvas, "labels");
        const values = readArray(wardCanvas, "values");

        if (labels.length > 0 && values.length > 0) {
            new Chart(wardCanvas, {
                type: "bar",

                data: {
                    labels: labels,

                    datasets: [{
                        label: "Applications",
                        data: values,
                        backgroundColor: "#3b82f6",
                        borderRadius: 6,
                        maxBarThickness: 55
                    }]
                },

                options: {
                    responsive: true,
                    maintainAspectRatio: false,

                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                precision: 0
                            }
                        }
                    },

                    plugins: {
                        legend: {
                            display: false
                        }
                    }
                }
            });
        } else {
            wardCanvas.parentElement.innerHTML =
                '<p class="analytics-empty">No ward application data available yet.</p>';
        }
    }

    // =====================================
    // 3. OFFICER REVIEW ACTIVITY CHART
    // =====================================

    const officerCanvas = document.getElementById("officerChart");

    if (officerCanvas) {
        const wardApproved = Number(officerCanvas.dataset.wardApproved || 0);
        const wardRejected = Number(officerCanvas.dataset.wardRejected || 0);
        const daoApproved = Number(officerCanvas.dataset.daoApproved || 0);
        const daoRejected = Number(officerCanvas.dataset.daoRejected || 0);

        new Chart(officerCanvas, {
            type: "bar",

            data: {
                labels: ["Ward Officers", "DAO Officers"],

                datasets: [
                    {
                        label: "Approved",
                        data: [wardApproved, daoApproved],
                        backgroundColor: "#22c55e",
                        borderRadius: 5
                    },
                    {
                        label: "Rejected",
                        data: [wardRejected, daoRejected],
                        backgroundColor: "#ef4444",
                        borderRadius: 5
                    }
                ]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        }
                    }
                },

                plugins: {
                    legend: {
                        position: "bottom"
                    }
                }
            }
        });




    // =====================================
    // 4. SIX-MONTH APPLICATION TREND CHART
    // =====================================

    const monthlyCanvas = document.getElementById("monthlyChart");

    if (monthlyCanvas) {
        const labels = readArray(monthlyCanvas, "labels");
        const submitted = readArray(monthlyCanvas, "submitted");
        const issued = readArray(monthlyCanvas, "issued");

        new Chart(monthlyCanvas, {
            type: "line",

            data: {
                labels: labels,

                datasets: [
                    {
                        label: "Applications Submitted",
                        data: submitted,
                        borderColor: "#3b82f6",
                        backgroundColor: "rgba(59, 130, 246, 0.12)",
                        fill: true,
                        tension: 0.3
                    },
                    {
                        label: "Citizenships Issued",
                        data: issued,
                        borderColor: "#22c55e",
                        backgroundColor: "rgba(34, 197, 94, 0.12)",
                        fill: true,
                        tension: 0.3
                    }
                ]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        }
                    }
                },

                plugins: {
                    legend: {
                        position: "bottom"
                    }
                }
            }
        });
    }

    }
});
