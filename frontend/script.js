
function searchInternships() {

    const searchValue = document
        .getElementById("searchInput")
        .value.toLowerCase();

    const cards = document.querySelectorAll(
        ".internship-card"
    );

    let found = 0;

    cards.forEach(card => {

        const content = card.innerText.toLowerCase();

        if (content.includes(searchValue)) {
            card.style.display = "block";
            found++;
        } else {
            card.style.display = "none";
        }

    });

    document.getElementById("noResults").innerText =
        found === 0 ? "No internships found." : "";

}
