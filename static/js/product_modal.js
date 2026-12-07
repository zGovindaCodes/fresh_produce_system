const modalTriggers = new WeakMap();

document.addEventListener("show.bs.modal", function (event) {
    const modal = event.target;
    if (!(modal instanceof HTMLElement) || !modal.classList.contains("modal")) {
        return;
    }

    modalTriggers.delete(modal);
    if (event.relatedTarget instanceof HTMLElement) {
        modalTriggers.set(modal, event.relatedTarget);
    } else {
        const activeElement = document.activeElement;
        const trigger = activeElement instanceof HTMLElement
            && !modal.contains(activeElement)
            ? activeElement
            : null;
        if (trigger) {
            modalTriggers.set(modal, trigger);
        }
    }
});

document.addEventListener("hide.bs.modal", function (event) {
    const modal = event.target;
    if (!(modal instanceof HTMLElement) || !modal.classList.contains("modal")) {
        return;
    }

    const activeElement = document.activeElement;
    if (activeElement instanceof HTMLElement && modal.contains(activeElement)) {
        activeElement.blur();
    }
});

document.addEventListener("hidden.bs.modal", function (event) {
    const modal = event.target;
    if (!(modal instanceof HTMLElement) || !modal.classList.contains("modal")) {
        return;
    }

    const trigger = modalTriggers.get(modal);
    if (trigger?.isConnected) {
        trigger.focus();
    }
    modalTriggers.delete(modal);
});

document.addEventListener("submit", async function (event) {

    const form = event.target;

    if (form.id === "addCategoryForm") {

        event.preventDefault();

        console.log("Category form intercepted");

        await saveModalItem(
            form,
            "productCategory",
            "addCategoryModal",
            "categoryError"
        );

    }

    if (form.id === "addUOMForm") {

        event.preventDefault();

        console.log("UOM form intercepted");

        await saveModalItem(
            form,
            "productUnit",
            "addUOMModal",
            "uomError"
        );

    }

    // Shared customer modal (customer/modals/add_customer_modal.html).
    // POS: selects the new customer in #customerId. Customer list: reloads.
    if (form.id === "addCustomerForm") {

        event.preventDefault();

        await saveModalItem(
            form,
            "customerId",
            "addCustomerModal",
            "customerError"
        );

    }

});


// Save Category or Unit of Measurement
async function saveModalItem(
    form,
    selectId,
    modalId,
    errorId
) {

    const errorElement = document.getElementById(errorId);
    const selectElement = document.getElementById(selectId);
    const modalElement = document.getElementById(modalId);
    const submitButton = form.querySelector('[type="submit"]');

    errorElement.textContent = "";
    errorElement.classList.add("d-none");
    submitButton.disabled = true;

    const showError = (message) => {
        errorElement.textContent = message;
        errorElement.classList.remove("d-none");
    };

    try {

        // Send form data to Django
        const response = await fetch(form.action, {

            method: "POST",

            body: new FormData(form),

            headers: {
                "X-Requested-With": "XMLHttpRequest"
            }

        });

        // Handle permission errors
        if (response.status === 403) {

            showError(
                "You do not have permission to perform this action."
            );

            return;
        }

        // Receive Django JSON response
        const data = await response.json();

        console.log("Server response:", data);

        // Display validation errors
        if (!response.ok || !data.success) {

            showError(data.error || "Unable to save.");

            return;
        }

        // Check whether the product dropdown exists
        if (selectElement) {

            // Add Product or Edit Product page
            const option = new Option(
                data.name,
                data.id,
                false,
                true
            );

            selectElement.add(option);

            selectElement.value = data.id;

            selectElement.dispatchEvent(
                new Event("change", { bubbles: true })
            );

        }

        // Reset the modal form
        form.reset();

        // Close the modal
        bootstrap.Modal
            .getOrCreateInstance(modalElement)
            .hide();

        // Refresh only if there is no product dropdown
        if (!selectElement) {

            window.location.reload();

        }

    } catch (error) {

        console.error("Error saving item:", error);

        showError(
            "An unexpected error occurred. Please try again."
        );

    } finally {

        submitButton.disabled = false;

    }

}