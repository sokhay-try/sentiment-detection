let sentimentChart = null;

async function uploadCSV() {
    const fileInput = document.getElementById("csvFile");
    const file = fileInput.files[0];

    if (!file) {
        alert("Please upload a CSV file.");
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    document.getElementById("loading").classList.remove("hidden");

    const res = await fetch("http://localhost:8000/analyze", {
        method: "POST",
        body: formData
    });

    const data = await res.json();

    document.getElementById("loading").classList.add("hidden");

    displayResults(data.results);
    drawPieChart(data.results);
}

function displayResults(list) {
    const container = document.getElementById("results");
    container.innerHTML = "";

    let counters = { POSITIVE: 0, NEGATIVE: 0, NEUTRAL: 0, MIXED: 0 };

    list.forEach(item => {
        counters[item.sentiment]++;

        const color =
            item.sentiment === "POSITIVE" ? "bg-green-100 text-green-700" :
            item.sentiment === "NEGATIVE" ? "bg-red-100 text-red-700" :
            item.sentiment === "NEUTRAL"  ? "bg-gray-200 text-gray-700" :
            "bg-yellow-100 text-yellow-700";

        container.innerHTML += `
            <div class="border p-4 rounded mb-3 bg-gray-50">
                <div class="flex justify-between">
                    <p class="text-lg">${item.text}</p>
                    <span class="px-3 py-1 rounded ${color}">
                        ${item.sentiment}
                    </span>
                </div>
            </div>
        `;
    });

    const total = list.length;
    container.innerHTML += `
        <h2 class="text-xl font-bold mt-6 mb-2">Summary</h2>
        <p><b>POSITIVE:</b> ${(counters.POSITIVE / total * 100).toFixed(2)}%</p>
        <p><b>NEGATIVE:</b> ${(counters.NEGATIVE / total * 100).toFixed(2)}%</p>
        <p><b>NEUTRAL:</b>  ${(counters.NEUTRAL  / total * 100).toFixed(2)}%</p>
        <p><b>MIXED:</b>    ${(counters.MIXED    / total * 100).toFixed(2)}%</p>
    `;
}

function drawPieChart(list) {
    const count = { POSITIVE: 0, NEGATIVE: 0, NEUTRAL: 0, MIXED: 0 };
    list.forEach(item => count[item.sentiment]++);

    const ctx = document.getElementById('sentimentChart').getContext('2d');

    // Remove old chart
    if (sentimentChart !== null) {
        sentimentChart.destroy();
    }

    sentimentChart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: ['Positive', 'Negative', 'Neutral', 'Mixed'],
            datasets: [{
                data: [
                    count.POSITIVE,
                    count.NEGATIVE,
                    count.NEUTRAL,
                    count.MIXED
                ],
                backgroundColor: [
                    '#4ade80',  // green
                    '#f87171',  // red
                    '#9ca3af',  // gray
                    '#facc15'   // yellow
                ]
            }]
        }
    });
}
