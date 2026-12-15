let chart;
let markers;

const map = L.map("map").setView([25, 0], 2);

L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "&copy; OpenStreetMap contributors"
}).addTo(map);


async function getData(url) {
    const response = await fetch(url);

    if (!response.ok) {
        throw new Error("Request failed");
    }

    return await response.json();
}


let suggestionRequest = 0;

function hideSuggestions() {
    // Also invalidate any request that is still waiting for a response.
    suggestionRequest++;
    document.getElementById("suggestions").replaceChildren();
    document.getElementById("suggestions").hidden = true;
    document.getElementById("text").setAttribute("aria-expanded", "false");
}

document.addEventListener("click", event => {
    if (!event.target.closest(".autocomplete")) hideSuggestions();
});

async function loadSuggestions() {
    const text = document.getElementById("text").value;
    const list = document.getElementById("suggestions");

    hideSuggestions();
    const request = suggestionRequest;

    if (text.length < 3) return;

    try {
        const titles = await getData(
            "/autocomplete?text=" + encodeURIComponent(text)
        );

        if (request !== suggestionRequest) return;

        for (const title of titles) {
            const option = document.createElement("button");
            option.type = "button";
            option.textContent = title;
            option.addEventListener("click", () => {
                document.getElementById("text").value = title;
                hideSuggestions();
                document.getElementById("text").focus();
            });
            list.appendChild(option);
        }
        list.hidden = titles.length === 0;
        document.getElementById("text").setAttribute("aria-expanded", String(!list.hidden));
    } catch {
        if (request === suggestionRequest) hideSuggestions();
    }
}


async function search() {
    const params = new URLSearchParams({
        text: document.getElementById("text").value,
        time: document.getElementById("time").value,
        place: document.getElementById("place").value
    });

    const results = document.getElementById("results");
    const status = document.getElementById("status");

    status.textContent = "Searching...";
    results.replaceChildren();

    try {
        const articles = await getData("/search?" + params);

        for (const article of articles) {
            const item = document.createElement("article");

            const title = document.createElement("h3");
            title.textContent = article.title || "No title";

            const info = document.createElement("p");
            info.textContent = article.date + " | Score: " + article.score;

            const content = document.createElement("p");
            content.textContent = article.content || "";

            item.append(title, info, content);
            results.appendChild(item);
        }

        status.textContent = articles.length + " results";
    } catch {
        status.textContent = "Search failed. Check Elasticsearch.";
    }
}


async function loadPlaces() {
    try {
        const data = await getData("/georeferences");

        const places = document.getElementById("places");
        const reuters = document.getElementById("reutersPlaces");

        places.replaceChildren();
        reuters.replaceChildren();

        if (markers) map.removeLayer(markers);

        markers = L.layerGroup().addTo(map);

        for (const item of data.extracted) {
            const row = document.createElement("p");
            row.textContent = item.place + ": " + item.count;
            places.appendChild(row);

            if (item.location) {
                L.marker([
                    item.location.lat,
                    item.location.lon
                ]).addTo(markers);
            }
        }

        for (const item of data.reuters) {
            const row = document.createElement("p");
            row.textContent = item.key + ": " + item.doc_count;
            reuters.appendChild(row);
        }
    } catch {
        alert("Could not load geographic data.");
    }
}


async function loadHistogram() {
    const params = new URLSearchParams({
        text: document.getElementById("text").value,
        time: document.getElementById("time").value,
        place: document.getElementById("place").value
    });

    try {
        const data = await getData("/histogram?" + params);

        if (chart) chart.destroy();

        chart = new Chart(document.getElementById("histogram"), {
            type: "bar",
            data: {
                labels: data.map(item => item.date),
                datasets: [{
                    label: "Articles per day",
                    data: data.map(item => item.count),
                    backgroundColor: "#365975"
                }]
            }
        });
    } catch {
        alert("Could not load histogram.");
    }
}
