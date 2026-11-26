document.addEventListener("click", function (event) {

    const addButton = event.target.closest(
        '[data-action="add-purchase-item"]'
    );

    if (addButton) {

        addPurchaseItem(
            addButton.closest("form")
        );

    }

    const removeButton = event.target.closest(
        '[data-action="remove-purchase-item"]'
    );

    if (removeButton) {

        removePurchaseItem(removeButton);

    }


});

function addPurchaseItem(form) {

    const container = form.querySelector(
        "#purchaseOrderItems"
    );

    const template = form.querySelector(
        "#emptyPurchaseItemForm"
    );

    const totalForms = form.querySelector(
        '[name="items-TOTAL_FORMS"]'
    );

    const formIndex = Number(totalForms.value);

    if (formIndex >= 100) {
        return;
    }

    const newForm = template.innerHTML.replace(
        /__prefix__/g,
        formIndex
    );

    container.insertAdjacentHTML(
        "beforeend",
        newForm
    );

    totalForms.value = formIndex + 1;

    calculatePurchaseTotal(form);

}


function removePurchaseItem(button) {

    const row = button.closest(
        ".purchase-item-row"
    );

    const form = button.closest("form");

    const deleteField = row.querySelector(
        '[name$="-DELETE"]'
    );

    if (deleteField) {

        deleteField.checked = true;

        row.classList.add("d-none");

    }

    calculatePurchaseTotal(form);

}

function calculatePurchaseTotal(form) {

    let total = 0;

    const rows = form.querySelectorAll(
        ".purchase-item-row"
    );

    rows.forEach(function (row) {

        const deleteField = row.querySelector(
            '[name$="-DELETE"]'
        );

        if (deleteField && deleteField.checked) {
            return;
        }

        const quantity = Number(

            row.querySelector(
                '[name$="-quantity_ordered"]'
            ).value

        ) || 0;

        const unitCost = Number(

            row.querySelector(
                '[name$="-unit_cost"]'
            ).value

        ) || 0;

        const subtotal = quantity * unitCost;

        row.querySelector(
            ".line-total"
        ).textContent = subtotal.toFixed(2);

        total += subtotal;

    });

    form.querySelector(
        "#purchaseOrderTotal"
    ).textContent = total.toLocaleString("en-US", {

        minimumFractionDigits: 2,

        maximumFractionDigits: 2

    });

}

document.addEventListener("input", function (event) {

    const form = event.target.closest(
        "#purchaseOrderForm"
    );

    if (!form) {
        return;
    }

    if (

        event.target.matches(
            '[name$="-quantity_ordered"]'
        )

        ||

        event.target.matches(
            '[name$="-unit_cost"]'
        )

    ) {

        calculatePurchaseTotal(form);

    }

});

document.addEventListener("DOMContentLoaded", function () {

    const form = document.getElementById(
        "purchaseOrderForm"
    );

    if (form) {
        calculatePurchaseTotal(form);
    }

});

