
document.getElementById("registerForm")
.addEventListener("submit", async function(event) {

    event.preventDefault();

    const name = document.getElementById("name").value;
    const email = document.getElementById("email").value;
    const college = document.getElementById("college").value;
    const password = document.getElementById("password").value;

    const message = document.getElementById("message");

    try {

        const response = await fetch("/api/register", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                name: name,
                email: email,
                college: college,
                password: password
            })
        });

        const result = await response.json();

        message.textContent = result.message;

        if (result.success) {
            message.style.color = "green";

            setTimeout(() => {
                window.location.href = "/login.html";
            }, 1500);

        } else {
            message.style.color = "red";
        }

    } catch (error) {

        message.textContent = "Unable to connect to server.";
        message.style.color = "red";

    }

});
