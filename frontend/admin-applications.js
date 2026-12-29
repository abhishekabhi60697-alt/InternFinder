
document.addEventListener("DOMContentLoaded", () => {
    loadApplications();

    document.getElementById("logoutBtn").addEventListener("click", logoutAdmin);
});

async function loadApplications() {
    const table = document.getElementById("applicationsTable");
    const total = document.getElementById("totalApplications");

    try {
        const response = await fetch("/api/admin/applications");
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to load applications");
        }

        const applications = data.applications;

        total.textContent = `${data.total} Applications`;
        table.innerHTML = "";

        if (applications.length === 0) {
            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 7;
            cell.textContent = "No student applications found.";

            row.appendChild(cell);
            table.appendChild(row);
            return;
        }

        applications.forEach(application => {
            const row = document.createElement("tr");

            const values = [
                application.id,
                application.student_name,
                application.email,
                application.internship_title,
                application.company,
                formatDate(application.applied_date)
            ];

            values.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value ?? "-";
                row.appendChild(cell);
            });

            const statusCell = document.createElement("td");
            const statusSelect = document.createElement("select");

            ["Pending", "Shortlisted", "Rejected", "Accepted"].forEach(status => {
                const option = document.createElement("option");
                option.value = status;
                option.textContent = status;

                if (application.status === status) {
                    option.selected = true;
                }

                statusSelect.appendChild(option);
            });

            statusSelect.addEventListener("change", () => {
                updateApplicationStatus(
                    application.id,
                    statusSelect.value
                );
            });

            statusCell.appendChild(statusSelect);
            row.appendChild(statusCell);

            table.appendChild(row);
        });

    } catch (error) {
        console.error(error);
        table.innerHTML = "";

        const row = document.createElement("tr");
        const cell = document.createElement("td");

        cell.colSpan = 7;
        cell.textContent = error.message;

        row.appendChild(cell);
        table.appendChild(row);
    }
}

function formatDate(dateValue) {
    if (!dateValue) return "-";

    const date = new Date(dateValue);

    if (Number.isNaN(date.getTime())) {
        return String(dateValue);
    }

    return date.toLocaleDateString("en-IN");
}

async function updateApplicationStatus(id, status) {
    try {
        const response = await fetch(`/api/admin/applications/${id}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ status: status })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to update status");
        }

        alert(data.message);
        loadApplications();

    } catch (error) {
        alert(error.message);
        loadApplications();
    }
}

async function logoutAdmin() {
    try {
        await fetch("/api/admin-logout", {
            method: "POST"
        });

        window.location.href = "/admin-login";

    } catch (error) {
        alert("Unable to logout. Please try again.");
    }
}
