console.log("SCRIPT LOADED");
let tasks = [];

// Add task manually
document.getElementById("taskForm").addEventListener("submit", (e) => {
    e.preventDefault();

    const task = {
        title: document.getElementById("title").value,
        due_date: document.getElementById("due_date").value,
        estimated_hours: Number(document.getElementById("estimated_hours").value),
        importance: Number(document.getElementById("importance").value),
        dependencies: document.getElementById("dependencies").value
            ? document.getElementById("dependencies").value.split(",").map(n => Number(n.trim()))
            : []
    };

    tasks.push(task);
    alert("Task Added!");
    e.target.reset();
});

// Bulk JSON input
document.getElementById("loadBulk").addEventListener("click", () => {
    try {
        const raw = document.getElementById("bulkInput").value;
        const parsed = JSON.parse(raw);

        if (!Array.isArray(parsed)) {
            alert("Please provide a JSON array of tasks.");
            return;
        }

        tasks = tasks.concat(parsed);
        alert("Bulk tasks added!");
    } catch {
        alert("Invalid JSON");
    }
});

// Analyze Tasks — send tasks array to backend
document.getElementById("analyzeBtn").addEventListener("click", async () => {
    if (tasks.length === 0) return alert("No tasks to analyze!");

    // ⬇️ ADD THIS LINE
    console.log("Sending to backend:", tasks);

    const strategy = document.getElementById("strategy").value;

    try {
        const res = await fetch(`http://127.0.0.1:8000/api/tasks/analyze/?strategy=${strategy}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(tasks), // only the array of tasks
        });

        if (!res.ok) {
            const err = await res.json();
            alert("Error: " + JSON.stringify(err));
            return;
        }

        const data = await res.json();
        showResults(data);
    } catch (err) {
        alert("Network or server error: " + err);
    }
});


// Display results
function showResults(list) {
    const container = document.getElementById("results");
    container.innerHTML = "";

    list.forEach(task => {
        const div = document.createElement("div");
        div.className = "task-card";

        div.innerHTML = `
            <h3>${task.title}</h3>
            <p><b>Score:</b> ${task.score}</p>
            <p><b>Due:</b> ${task.due_date}</p>
            <p><b>Effort:</b> ${task.estimated_hours} hours</p>
            <p><b>Importance:</b> ${task.importance}/10</p>
            <div class="explanation">
                <p><b>Urgency Score:</b> ${task.explanation.urgency_score}</p>
                <p><b>Impact Score:</b> ${task.explanation.importance_score}</p>
                <p><b>Effort Score:</b> ${task.explanation.effort_score}</p>
                <p><b>Dependency Score:</b> ${task.explanation.dependency_score}</p>
            </div>
        `;

        container.appendChild(div);
    });
}
