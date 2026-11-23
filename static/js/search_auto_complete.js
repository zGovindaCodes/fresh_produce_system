
document.addEventListener("input", async function (event) {

    console.log("Input detected:", event.target.id);

    if (event.target.id !== "search_Products") return;

    console.log("Product search detected!");

    // Rest of your existing code...
});

document.addEventListener("input", async function (event) {

    if (event.target.id !== "search_Products") return;

    const input = event.target;
    const dropdown = document.getElementById("searchSuggestions");

    const query = input.value.trim();

    if (query.length < 2) {
        dropdown.classList.add("d-none");
        dropdown.replaceChildren();
        return;
    }

    const url = input.dataset.autocompleteUrl;

    try {
        const response = await fetch(
            `${url}?q=${encodeURIComponent(query)}`
        );

        if (!response.ok) return;

        const data = await response.json();

        // Ignore results if the user has typed something else
        if (input.value.trim() !== query) return;

        dropdown.replaceChildren();

        if (data.products.length === 0) {
            dropdown.classList.add("d-none");
            return;
        }

        data.products.forEach(product => {

            const item = document.createElement("a");

            item.href = product.url;

            item.className = "list-group-item list-group-item-action";

            item.textContent = `${product.name} (${product.sku || ""}) Price: $${product.selling_price || ""}`;

            dropdown.appendChild(item);

        });

        dropdown.classList.remove("d-none");

    } catch (error) {
        console.error("Autocomplete error:", error);
    }
});

document.addEventListener("click", function (event) {

    const dropdown = document.getElementById("searchSuggestions");
    const input = document.getElementById("search_Products");

    if (!dropdown || !input) return;

    if (!dropdown.contains(event.target) && event.target !== input) {
        dropdown.classList.add("d-none");
    }
});
