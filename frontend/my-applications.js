
async function loadApplications() {

    const applicationsList = document.getElementById("applicationsList");

    try {

        const response = await fetch("/api/my-applications");
        const data = await response.json();

        if (!response.ok) {
            applicationsList.textContent =
                data.message || "Please login first.";
            return;
        }

        const applications = data.applications;

        if (applications.length === 0) {
            applicationsList.innerHTML =
                "<h3>You have not applied for any internships yet.</h3>";
            return;
        }

        applicationsList.innerHTML = "";

        applications.forEach(application => {

            const card = document.createElement("div");
            card.className = "internship-card";

            const title = document.createElement("h3");
            title.textContent = application.title;

            const company = document.createElement("p");
            company.textContent = "Company: " + application.company;

            const location = document.createElement("p");
            location.textContent =
                "Location: " + (application.location || "Not specified");

            const status = document.createElement("p");
            status.textContent = "Application Status: " + application.status;

            const date = document.createElement("p");

            date.textContent = "Applied Date: " +
                new Date(application.applied_date).toLocaleString();

            card.append(
                title,
                company,
                location,
                status,
                date
            );

            applicationsList.appendChild(card);

        });

    } catch (error) {

        applicationsList.textContent =
            "Unable to load applications. Please try again.";

        console.error(error);
    }
}

loadApplications();
