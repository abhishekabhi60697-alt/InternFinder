
async function loadStudents() {
    const table = document.getElementById("students-table");
    const count = document.getElementById("student-count");

    try {
        const response = await fetch("/api/admin/students");
        const data = await response.json();

        if (!response.ok) {
            table.innerHTML = `
                <tr>
                    <td colspan="5" class="empty-message">
                        Unable to load students. Please login again.
                    </td>
                </tr>
            `;
            return;
        }

        count.textContent = `Total Students: ${data.total}`;

        if (data.students.length === 0) {
            table.innerHTML = `
                <tr>
                    <td colspan="5" class="empty-message">
                        No students registered yet.
                    </td>
                </tr>
            `;
            return;
        }

        table.innerHTML = "";

        data.students.forEach(student => {
            const row = document.createElement("tr");

            const values = [
                student.id,
                student.name,
                student.email,
                student.college || "Not provided",
                student.skills || "Not provided"
            ];

            values.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            });

            table.appendChild(row);
        });

    } catch (error) {
        console.error("Error:", error);

        table.innerHTML = `
            <tr>
                <td colspan="5" class="empty-message">
                    Server connection failed.
                </td>
            </tr>
        `;
    }
}

// Admin logout
async function adminLogout() {
    if (!confirm("Are you sure you want to logout?")) {
        return;
    }

    try {
        const response = await fetch("/api/admin-logout", {
            method: "POST"
        });

        if (response.ok) {
            window.location.href = "/admin-login";
        } else {
            alert("Logout failed.");
        }

    } catch (error) {
        alert("Unable to logout.");
        console.error(error);
    }
}

// Load students when page opens
document.addEventListener("DOMContentLoaded", loadStudents);
