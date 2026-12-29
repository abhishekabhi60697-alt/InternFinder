
async function loadInternships() {

    const internshipList = document.getElementById("internshipList");
    const studentSkills = document.getElementById("studentSkills");

    try {

        const response = await fetch("/api/recommended-internships");
        const data = await response.json();

        if (!response.ok) {
            internshipList.innerHTML = data.message || "Please login first.";
            return;
        }

        // Display student skills
        const profileResponse = await fetch("/api/profile");
        const profileData = await profileResponse.json();

        if (profileData.logged_in) {
            studentSkills.innerHTML =
                "<strong>Your Skills:</strong> " +
                (profileData.student.skills || "No skills added yet");
        }

        const internships = data.internships;

        if (internships.length === 0) {
            internshipList.innerHTML = "No internships available.";
            return;
        }

        internshipList.innerHTML = "";

        internships.forEach(internship => {

            const card = document.createElement("div");
            card.className = "internship-card";

            const title = document.createElement("h3");
            title.textContent = internship.title;

            const company = document.createElement("p");
            company.textContent = "Company: " + internship.company;

            const location = document.createElement("p");
            location.textContent =
                "Location: " + (internship.location || "Not specified");

            const skills = document.createElement("p");
            skills.textContent =
                "Required Skills: " +
                (internship.skills_required || "Not specified");

            const stipend = document.createElement("p");
            stipend.textContent =
                "Stipend: " + (internship.stipend || "Not specified");

            const duration = document.createElement("p");
            duration.textContent =
                "Duration: " + (internship.duration || "Not specified");

            const match = document.createElement("h3");
            match.className = "match";
            match.textContent =
                "Skill Match: " + internship.matching_percentage + "%";

            const matched = document.createElement("p");
            matched.textContent =
                "Matched Skills: " +
                (internship.matched_skills.length
                    ? internship.matched_skills.join(", ")
                    : "No matching skills");

            // Apply Now button
            const applyButton = document.createElement("button");
            applyButton.textContent = "Apply Now";
            applyButton.className = "apply-button";

            applyButton.addEventListener("click", async function () {

                applyButton.disabled = true;
                applyButton.textContent = "Applying...";

                try {

                    const applyResponse = await fetch(
                        `/api/apply/${internship.id}`,
                        {
                            method: "POST"
                        }
                    );

                    const applyData = await applyResponse.json();

                    alert(applyData.message);

                    if (applyResponse.ok) {
                        applyButton.textContent = "Applied";
                    } else {
                        applyButton.disabled = false;
                        applyButton.textContent = "Apply Now";
                    }

                } catch (error) {

                    alert("Unable to submit application. Please try again.");

                    applyButton.disabled = false;
                    applyButton.textContent = "Apply Now";

                    console.error(error);
                }

            });

            card.append(
                title,
                company,
                location,
                skills,
                stipend,
                duration,
                match,
                matched,
                applyButton
            );

            internshipList.appendChild(card);

        });

    } catch (error) {

        internshipList.textContent =
            "Unable to load internships. Please try again.";

        console.error(error);
    }
}

loadInternships();
