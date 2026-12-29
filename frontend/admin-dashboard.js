
async function adminLogout() {

    const confirmLogout = confirm("Are you sure you want to logout?");

    if (!confirmLogout) {
        return;
    }

    try {

        const response = await fetch("/api/admin-logout", {
            method: "POST"
        });

        const data = await response.json();

        if (response.ok) {
            alert(data.message);
            window.location.href = "/admin-login";
        } else {
            alert("Logout failed. Please try again.");
        }

    } catch (error) {

        alert("Unable to logout.");
        console.error(error);
    }
}

// Load Admin Dashboard Statistics
async function loadDashboardStatistics() {

    const message = document.getElementById("statisticsMessage");

    try {
        const response = await fetch("/api/admin/statistics");
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to load statistics");
        }

        document.getElementById("totalStudents").textContent =
            data.total_students;

        document.getElementById("totalInternships").textContent =
            data.total_internships;

        document.getElementById("totalApplications").textContent =
            data.total_applications;

        document.getElementById("acceptedApplications").textContent =
            data.accepted_applications;

        message.textContent = "";

    } catch (error) {
        console.error("Statistics error:", error);
        message.textContent = "Unable to load dashboard statistics.";
    }
}

// Load statistics when dashboard opens
document.addEventListener("DOMContentLoaded", () => {
    loadDashboardStatistics();
});
