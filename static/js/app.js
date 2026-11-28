
const API = "http://127.0.0.1:5000/api";

let trips = [];
let selectedTrip = null;

const money = value =>
    "₹" + Number(value || 0).toLocaleString("en-IN");

async function api(url, options = {}) {
    const response = await fetch(API + url, {
        headers: { "Content-Type": "application/json" },
        ...options
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Something went wrong");
    }

    return data;
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

async function loadTrips() {
    try {
        trips = await api("/trips");

        if (selectedTrip) {
            selectedTrip = trips.find(t => t.id === selectedTrip.id) || null;
        }

        renderDashboard();
    } catch (error) {
        alert(error.message);
    }
}

function renderDashboard() {
    document.getElementById("tripCount").textContent = trips.length;

    const totalBudget = trips.reduce((sum, t) => sum + t.budget, 0);
    const totalActual = trips.reduce((sum, t) => sum + t.actual_total, 0);

    document.getElementById("totalBudget").textContent = money(totalBudget);
    document.getElementById("totalActual").textContent = money(totalActual);

    const percentage = totalBudget > 0
        ? Math.min((totalActual / totalBudget) * 100, 100)
        : 0;

    document.getElementById("budgetProgress").style.width = percentage + "%";

    document.getElementById("budgetText").textContent =
        `${money(totalActual)} spent out of ${money(totalBudget)} total trip budget (${percentage.toFixed(1)}%)`;

    renderTrips();
    renderActivities();
}

function renderTrips() {
    const container = document.getElementById("tripList");

    if (!trips.length) {
        container.innerHTML = `
            <div class="empty-state">
                <h3>✈ No adventures yet!</h3>
                <p>Create your first trip and start exploring.</p>
            </div>`;
        return;
    }

    container.innerHTML = trips.map((trip, index) => `
        <div class="trip-card">
            <div class="trip-banner">
                <div>
                    <h3>${escapeHTML(trip.destination)}</h3>
                    <p>${escapeHTML(trip.start_date || "Travel dates not set")}</p>
                </div>
                <span>${["🏝️", "🏔️", "🌆", "🌴"][index % 4]}</span>
            </div>

            <div class="trip-info">
                <h3>${escapeHTML(trip.name)}</h3>
                <p>Budget: ${money(trip.budget)}</p>
                <p>Spent: ${money(trip.actual_total)}</p>

                <div class="trip-actions">
                    <button onclick="selectTrip(${trip.id})">View Details</button>
                    <button onclick="addActivity(${trip.id})">+ Activity</button>
                    <button class="delete-btn" onclick="deleteTrip(${trip.id})">Delete</button>
                </div>
            </div>
        </div>
    `).join("");
}

function renderActivities() {
    const container = document.getElementById("activityList");

    if (!selectedTrip) {
        container.innerHTML = "Select a trip to see its activities.";
        return;
    }

    if (!selectedTrip.activities.length) {
        container.innerHTML = `
            <p>No activities yet. Add your first activity!</p>`;
        return;
    }

    const activities = [...selectedTrip.activities].sort((a, b) =>
        `${a.date} ${a.time}`.localeCompare(`${b.date} ${b.time}`)
    );

    container.innerHTML = `
        <h3>${escapeHTML(selectedTrip.name)}</h3>
        ${activities.map(activity => `
            <div class="activity-item">
                <div>
                    <strong>📍 ${escapeHTML(activity.title)}</strong>
                    <p>${escapeHTML(activity.date)} ${escapeHTML(activity.time)}</p>
                    <p>${escapeHTML(activity.description)}</p>
                    <p>Estimated: ${money(activity.estimated_cost)} |
                       Actual: ${money(activity.actual_cost)}</p>
                </div>
                <button onclick="updateActual(${activity.id})">Update Cost</button>
            </div>
        `).join("")}
    `;
}

async function openTripModal() {
    const name = prompt("Enter your trip name:");
    if (!name || !name.trim()) return;

    const destination = prompt("Enter destination:");
    if (!destination || !destination.trim()) return;

    const budgetInput = prompt("Enter your total trip budget:");
    if (budgetInput === null) return;

    const budget = Number(budgetInput);

    if (!Number.isFinite(budget) || budget < 0) {
        alert("Please enter a valid non-negative budget.");
        return;
    }

    try {
        await api("/trips", {
            method: "POST",
            body: JSON.stringify({
                name: name.trim(),
                destination: destination.trim(),
                budget
            })
        });

        await loadTrips();
        alert("Your trip was created successfully!");
    } catch (error) {
        alert(error.message);
    }
}

async function selectTrip(id) {
    try {
        selectedTrip = await api(`/trips/${id}`);
        renderActivities();

        document.getElementById("itinerary").scrollIntoView({
            behavior: "smooth"
        });
    } catch (error) {
        alert(error.message);
    }
}

async function addActivity(id) {
    const title = prompt("Activity name:");
    if (!title || !title.trim()) return;

    const date = prompt("Activity date (YYYY-MM-DD):") || "";
    const time = prompt("Activity time (HH:MM):") || "";

    const estimatedInput = prompt("Estimated cost:");
    if (estimatedInput === null) return;

    const estimated = Number(estimatedInput);

    if (!Number.isFinite(estimated) || estimated < 0) {
        alert("Enter a valid estimated cost.");
        return;
    }

    try {
        await api(`/trips/${id}/activities`, {
            method: "POST",
            body: JSON.stringify({
                title: title.trim(),
                date,
                time,
                estimated_cost: estimated,
                actual_cost: 0
            })
        });

        selectedTrip = await api(`/trips/${id}`);
        await loadTrips();
        renderActivities();
        alert("Activity added!");
    } catch (error) {
        alert(error.message);
    }
}

async function updateActual(activityId) {
    const input = prompt("Enter actual expense:");

    if (input === null) return;

    const actual = Number(input);

    if (!Number.isFinite(actual) || actual < 0) {
        alert("Enter a valid expense.");
        return;
    }

    try {
        const updated = await api(`/activities/${activityId}`, {
            method: "PUT",
            body: JSON.stringify({ actual_cost: actual })
        });

        selectedTrip = updated;
        await loadTrips();
        renderActivities();
    } catch (error) {
        alert(error.message);
    }
}

async function deleteTrip(id) {
    if (!confirm("Are you sure you want to delete this trip?")) return;

    try {
        await api(`/trips/${id}`, { method: "DELETE" });

        if (selectedTrip?.id === id) {
            selectedTrip = null;
        }

        await loadTrips();
    } catch (error) {
        alert(error.message);
    }
}

function askAssistant() {
    const question = document.getElementById("question").value.trim();
    const answer = document.getElementById("answer");

    if (!question) {
        answer.textContent = "Please enter a question first.";
        return;
    }

    const q = question.toLowerCase();

    if (q.includes("budget") || q.includes("expense")) {
        const spent = trips.reduce((s, t) => s + t.actual_total, 0);
        const budget = trips.reduce((s, t) => s + t.budget, 0);
        answer.textContent =
            `Your total budget is ${money(budget)} and your recorded expenses are ${money(spent)}.`;
    } else if (q.includes("itinerary") || q.includes("plan")) {
        answer.textContent =
            "Start by selecting your destination, grouping nearby attractions together, and planning travel time between activities.";
    } else if (q.includes("pack")) {
        answer.textContent =
            "Pack travel documents, chargers, comfortable clothing, toiletries, medicines and destination-appropriate footwear.";
    } else {
        answer.textContent =
            "Try asking about your budget, itinerary planning or packing suggestions. This is the basic assistant demo; connect an AI API for conversational answers.";
    }
}

loadTrips();
