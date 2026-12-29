
// ==============================
// LOAD STUDENT DASHBOARD
// ==============================

async function loadDashboard() {

    try {

        const response = await fetch("/api/profile");
        const result = await response.json();

        if (!response.ok || !result.logged_in) {
            window.location.href = "/login.html";
            return;
        }

        const student = result.student;

        document.getElementById("welcome").textContent =
            "Welcome, " + student.name + "!";

        document.getElementById("studentName").textContent =
            student.name || "Not provided";

        document.getElementById("studentEmail").textContent =
            student.email || "Not provided";

        document.getElementById("studentCollege").textContent =
            student.college || "Not provided";

        document.getElementById("studentSkills").textContent =
            student.skills || "Not added yet";

    } catch (error) {

        document.getElementById("message").textContent =
            "Unable to load dashboard.";

        console.error(error);
    }
}


// ==============================
// UPDATE STUDENT SKILLS
// ==============================

document.getElementById("skillsForm")
.addEventListener("submit", async function(event) {

    event.preventDefault();

    const skills = document.getElementById("skillsInput").value.trim();
    const message = document.getElementById("skillsMessage");

    try {

        const response = await fetch("/api/update-skills", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                skills: skills
            })

        });

        const result = await response.json();

        message.textContent = result.message;

        if (result.success) {

            message.style.color = "green";

            document.getElementById("studentSkills").textContent =
                skills;

            document.getElementById("skillsInput").value = "";

        } else {

            message.style.color = "red";
        }

    } catch (error) {

        message.textContent = "Unable to update skills.";
        message.style.color = "red";

        console.error(error);
    }

});


// ==============================
// STUDENT LOGOUT
// ==============================

document.getElementById("logoutButton")
.addEventListener("click", async function() {

    try {

        const response = await fetch("/api/logout", {
            method: "POST"
        });

        const result = await response.json();

        if (result.success) {
            window.location.href = "/login.html";
        }

    } catch (error) {

        document.getElementById("message").textContent =
            "Unable to logout.";
    }

});


// ==============================
// LOAD APPLICATION STATISTICS
// ==============================

async function loadStudentApplicationStatistics() {

    const message = document.getElementById("applicationStatsMessage");

    try {

        const response = await fetch("/api/student/statistics");
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to load statistics");
        }

        document.getElementById("studentTotalApplications").textContent =
            data.total_applications;

        document.getElementById("studentPendingApplications").textContent =
            data.pending_applications;

        document.getElementById("studentAcceptedApplications").textContent =
            data.accepted_applications;

        document.getElementById("studentRejectedApplications").textContent =
            data.rejected_applications;

        message.textContent = "";

    } catch (error) {

        console.error("Statistics error:", error);
        message.textContent = "Unable to load application statistics.";
    }
}


// ==============================
// LOAD STUDENT NOTIFICATIONS
// ==============================

async function loadStudentNotifications() {

    const notificationArea =
        document.getElementById("studentNotifications");

    try {

        const response = await fetch("/api/my-applications");
        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Unable to load notifications");
        }

        const applications = result.applications || [];

        if (applications.length === 0) {

            notificationArea.innerHTML =
                "<p>You don't have any notifications yet. Apply for an internship to get started!</p>";

            return;
        }

        notificationArea.innerHTML = "";

        applications.forEach(application => {

           const notification = document.createElement("div");

notification.className = "student-notification";

if (application.status === "Accepted") {
    notification.classList.add("notification-accepted");
} else if (application.status === "Rejected") {
    notification.classList.add("notification-rejected");
} else if (application.status === "Shortlisted") {
    notification.classList.add("notification-shortlisted");
} else {
    notification.classList.add("notification-pending");
}

            const status = application.status || "Pending";

            let icon = "🔔";

            if (status === "Accepted") {
                icon = "✅";
            } else if (status === "Rejected") {
                icon = "❌";
            } else if (status === "Shortlisted") {
                icon = "⭐";
            } else {
                icon = "⏳";
            }

            const title = document.createElement("strong");
            title.textContent = icon + " " + status;

            const details = document.createElement("p");
            details.textContent =
                "Your application for " +
                (application.title || application.internship_title || "an internship") +
                " at " +
                (application.company || "the company") +
                " is currently " + status + ".";

            notification.appendChild(title);
            notification.appendChild(details);

            notificationArea.appendChild(notification);

        });

    } catch (error) {

        console.error("Notification error:", error);

        notificationArea.textContent =
            "Unable to load notifications. Please try again.";
    }
}


// ==============================
// START DASHBOARD
// ==============================

// ==============================
// START DASHBOARD
// ==============================

loadDashboard();
loadStudentApplicationStatistics();
loadStudentNotifications();

// Automatically refresh statistics and notifications every 30 seconds
setInterval(() => {

    loadStudentApplicationStatistics();
    loadStudentNotifications();

}, 30000);