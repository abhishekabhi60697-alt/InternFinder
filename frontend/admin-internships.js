
const internshipForm = document.getElementById("add-internship-form");

const internshipFields = [
    "title",
    "company",
    "location",
    "skills",
    "stipend",
    "duration",
    "description"
];

// Show add form
function showAddForm() {
    internshipForm.reset();

    document.getElementById("internship-id").value = "";
    document.getElementById("form-title").textContent = "Add New Internship";
    document.querySelector(".save-btn").textContent = "Save Internship";

    document.getElementById("internship-form").style.display = "block";
    document.getElementById("internship-form").scrollIntoView({
        behavior: "smooth"
    });
}

// Hide form
function hideForm() {
    document.getElementById("internship-form").style.display = "none";
}

// Load internships
async function loadInternships() {
    const table = document.getElementById("internships-table");

    try {
        const response = await fetch("/api/admin/internships");
        const data = await response.json();

        if (!response.ok) {
            table.innerHTML = `
                <tr>
                    <td colspan="7">Unable to load internships. Please login again.</td>
                </tr>
            `;
            return;
        }

        if (data.internships.length === 0) {
            table.innerHTML = `
                <tr>
                    <td colspan="7">No internships available.</td>
                </tr>
            `;
            return;
        }

        table.innerHTML = "";

        data.internships.forEach(internship => {
            const row = document.createElement("tr");

            const values = [
                internship.id,
                internship.title,
                internship.company,
                internship.location,
                internship.stipend,
                internship.duration
            ];

            values.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            });

            const actions = document.createElement("td");

            const editButton = document.createElement("button");
            editButton.textContent = "Edit";
            editButton.className = "edit-btn";
            editButton.addEventListener("click", () => editInternship(internship));

            const deleteButton = document.createElement("button");
            deleteButton.textContent = "Delete";
            deleteButton.className = "delete-btn";
            deleteButton.addEventListener("click", () => deleteInternship(internship.id));

            actions.appendChild(editButton);
            actions.appendChild(deleteButton);
            row.appendChild(actions);

            table.appendChild(row);
        });

    } catch (error) {
        console.error(error);
        table.innerHTML = `
            <tr>
                <td colspan="7">Server connection failed.</td>
            </tr>
        `;
    }
}

// Add or update internship
internshipForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const internshipId = document.getElementById("internship-id").value;

    const internshipData = {
        title: document.getElementById("title").value.trim(),
        company: document.getElementById("company").value.trim(),
        location: document.getElementById("location").value.trim(),
        skills_required: document.getElementById("skills").value.trim(),
        stipend: document.getElementById("stipend").value.trim(),
        duration: document.getElementById("duration").value.trim(),
        description: document.getElementById("description").value.trim()
    };

    const url = internshipId
        ? `/api/admin/internships/${internshipId}`
        : "/api/admin/internships";

    const method = internshipId ? "PUT" : "POST";

    try {
        const response = await fetch(url, {
            method: method,
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(internshipData)
        });

        const data = await response.json();

        if (response.ok) {
            alert(data.message);
            hideForm();
            loadInternships();
        } else {
            alert(data.message || "Unable to save internship.");
        }

    } catch (error) {
        console.error(error);
        alert("Server connection failed.");
    }
});

// Edit internship
function editInternship(internship) {
    document.getElementById("internship-id").value = internship.id;
    document.getElementById("title").value = internship.title;
    document.getElementById("company").value = internship.company;
    document.getElementById("location").value = internship.location;
    document.getElementById("skills").value = internship.skills_required;
    document.getElementById("stipend").value = internship.stipend;
    document.getElementById("duration").value = internship.duration;
    document.getElementById("description").value = internship.description;

    document.getElementById("form-title").textContent = "Edit Internship";
    document.querySelector(".save-btn").textContent = "Update Internship";

    document.getElementById("internship-form").style.display = "block";
    document.getElementById("internship-form").scrollIntoView({
        behavior: "smooth"
    });
}

// Delete internship
async function deleteInternship(id) {
    const confirmDelete = confirm(
        "Are you sure you want to delete this internship?"
    );

    if (!confirmDelete) return;

    try {
        const response = await fetch(`/api/admin/internships/${id}`, {
            method: "DELETE"
        });

        const data = await response.json();

        if (response.ok) {
            alert(data.message);
            loadInternships();
        } else {
            alert(data.message || "Unable to delete internship.");
        }

    } catch (error) {
        console.error(error);
        alert("Server connection failed.");
    }
}

// Admin logout
async function adminLogout() {
    if (!confirm("Are you sure you want to logout?")) return;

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
    }
}

// Load internships when page opens
document.addEventListener("DOMContentLoaded", loadInternships);
