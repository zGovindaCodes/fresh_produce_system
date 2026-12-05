
function initializePOS() {
    const productsElement = document.getElementById('posProductsData');
    const productCards = document.getElementById('productCards');

    if (!productsElement || !productCards || productCards.dataset.initialized) {
        return;
    }

    const products = JSON.parse(productsElement.textContent);
    const csrfToken = document.getElementById('posCsrfToken').value;
    const saleDetailUrlTemplate = productCards.dataset.saleDetailUrlTemplate;
    productCards.dataset.initialized = 'true';

    const cart = new Map();

    let selectedProduct = null;
    function getModalInstance(element) {
        if (window.bootstrap?.Modal) {
            return window.bootstrap.Modal.getOrCreateInstance(element);
        }

        return {
            show() {
                element.style.display = 'block';
                element.classList.add('show');
                element.removeAttribute('aria-hidden');
                element.setAttribute('aria-modal', 'true');
                document.body.classList.add('modal-open');
            },
            hide() {
                element.style.display = 'none';
                element.classList.remove('show');
                element.setAttribute('aria-hidden', 'true');
                element.removeAttribute('aria-modal');
                document.body.classList.remove('modal-open');
            }
        };
    }

    const quantityModal = getModalInstance(document.getElementById('quantityModal'));

    if (!window.bootstrap?.Modal) {
        document.querySelectorAll('[data-bs-toggle="modal"]').forEach((button) => {
            button.addEventListener('click', () => {
                const modal = document.querySelector(button.dataset.bsTarget);
                if (modal) getModalInstance(modal).show();
            });
        });

        document.querySelectorAll('[data-bs-dismiss="modal"]').forEach((button) => {
            button.addEventListener('click', () => {
                const modal = button.closest('.modal');
                if (modal) getModalInstance(modal).hide();
            });
        });
    }

    function requestProductQuantity(product) {
        selectedProduct = product;
        document.getElementById('quantityModalLabel').textContent = `Quantity for ${product.name}`;
        document.getElementById('productQuantity').value = '1';
        quantityModal.show();
    }

    document.getElementById('quantityForm').addEventListener('submit', (event) => {
        event.preventDefault();
        const quantity = parseFloat(document.getElementById('productQuantity').value);
        if (!selectedProduct || !Number.isFinite(quantity) || quantity <= 0) {
            return;
        }

        addToCart(selectedProduct, quantity);
        selectedProduct = null;
        quantityModal.hide();
    });

    function addToCart(product, quantity) {
        if (cart.has(product.id)) {
            const existingProduct = cart.get(product.id);
            existingProduct.quantity = parseFloat(existingProduct.quantity || 0) + quantity;
        } else {
            cart.set(product.id, { ...product, quantity });
        }
        renderCart();
    }

    function renderProductCards() {
        const container = document.getElementById('productCards');

        if (products.length === 0) {
            const emptyState = document.createElement('p');
            emptyState.className = 'col-12 text-center text-muted py-4 mb-0';
            emptyState.textContent = 'No active products found. Add or activate products to see them here.';
            container.appendChild(emptyState);
            return;
        }

        products.forEach((product) => {
            const column = document.createElement('div');
            column.className = 'col';

            const button = document.createElement('button');
            button.type = 'button';
            button.className = 'card h-100 w-100 text-start p-0 border product-card';
            button.setAttribute('aria-label', `Add ${product.name} to cart`);

            const imagePlaceholder = document.createElement('div');
            imagePlaceholder.className = 'd-flex align-items-center justify-content-center bg-light text-muted';
            imagePlaceholder.style.height = '110px';
            imagePlaceholder.setAttribute('aria-label', 'Product image placeholder');
            imagePlaceholder.innerHTML = '<i class="bi bi-image fs-1" aria-hidden="true"></i>';

            const details = document.createElement('div');
            details.className = 'card-body p-2';

            const name = document.createElement('div');
            name.className = 'fw-semibold text-truncate';
            name.textContent = product.name;

            const sku = document.createElement('div');
            sku.className = 'small text-muted text-truncate';
            sku.textContent = product.sku;

            const price = document.createElement('div');
            price.className = 'mt-1';
            price.textContent = `$${product.price}`;

            details.append(name, sku, price);
            button.append(imagePlaceholder, details);
            button.addEventListener('click', () => requestProductQuantity(product));
            column.appendChild(button);
            container.appendChild(column);
        });
    }

    renderProductCards();

    function recalc() {
        let total = 0;

        document.querySelectorAll('[data-line-total]').forEach((element) => {
            total += parseFloat(element.dataset.lineTotal || 0);
        });

        const discount = parseFloat(document.getElementById('discount').value || 0);
        const tax = parseFloat(document.getElementById('taxRate').value || 0);

        total = Math.max(0, total - discount) * (1 + tax / 100);

        document.getElementById('cartTotal').textContent = total.toFixed(2);
        document.getElementById('cartCount').textContent = [...cart.values()]
            .reduce((count, product) => count + (parseFloat(product.quantity) || 0), 0);
    }

    document.getElementById('posSearch').addEventListener('input', (event) => {
    const query = event.target.value.trim().toLowerCase();
    const dropdown = document.getElementById("searchSuggestions");

    // 1. Always reset and hide the dropdown first on every keystroke
    dropdown.innerHTML = '';
    dropdown.classList.add("d-none");

    // 2. Stop early if the query is shorter than 4 characters
    if (query.length < 2) {
        return;
    }

    const matchingProducts = products.filter((item) =>
        item.name.toLowerCase().includes(query) ||
        item.sku.toLowerCase().includes(query)
    );

    if (matchingProducts.length > 0) {
        for (const product of matchingProducts) {
            // Create each button properly so every suggestion can be clicked
            const button = document.createElement('button');
            button.type = 'button';
            button.className = 'list-group-item list-group-item-action';
            button.textContent = `${product.name} (${product.sku}) - $${product.price}`;

            // Add the selected product to the cart
            button.onclick = () => {
                requestProductQuantity(product);
                dropdown.classList.add("d-none");
                dropdown.innerHTML = '';
                event.target.value = '';
            };

            dropdown.appendChild(button);
        }

        dropdown.classList.remove("d-none");
    }
});
    function renderCart() {
        const body = document.getElementById('cartRows');
        body.innerHTML = '';

        if (cart.size === 0) {
            const emptyRow = document.createElement('tr');
            emptyRow.innerHTML = '<td colspan="5" class="text-center text-muted py-4">Your cart is empty. Select a product to get started.</td>';
            body.appendChild(emptyRow);
        }

        cart.forEach((product, productId) => {
            const row = document.createElement('tr');
            const lineTotal = parseFloat(product.price) * parseFloat(product.quantity || 0);

            row.innerHTML = `
                <td>
                    ${product.name}
                    <div class="small text-muted">${product.sku}</div>
                </td>
                <td class="text-end">${product.price}</td>
                <td>
                    <input type="number"
                           min="0.000"
                           step="1"
                           value="${product.quantity}"
                           class="form-control form-control-sm qty">
                </td>
                <td class="text-end" data-line-total="${lineTotal.toFixed(2)}">
                    ${lineTotal.toFixed(2)}
                </td>
                <td>
                    <button type="button" class="btn btn-sm btn-outline-danger remove">
                        [x]
                    </button>
                </td>
            `;

            row.querySelector('.qty').oninput = (event) => {
                product.quantity = event.target.value || '0';

                const updatedTotal = parseFloat(product.price)
                    * parseFloat(product.quantity || 0);
                const totalCell = row.querySelector('[data-line-total]');

                totalCell.dataset.lineTotal = updatedTotal.toFixed(2);
                totalCell.textContent = updatedTotal.toFixed(2);
                recalc();
            };

            row.querySelector('.remove').onclick = () => {
                cart.delete(productId);
                renderCart();
            };

            body.appendChild(row);
        });

        recalc();
    }

    document.getElementById('discount').oninput = recalc;
    document.getElementById('taxRate').oninput = recalc;

    document.getElementById('checkoutBtn').onclick = async () => {
        const items = [...cart.values()].map((product) => ({
            product_id: product.id,
            quantity: product.quantity,
            unit_price: product.price
        }));

        if (!items.length) {
            document.getElementById('checkoutError').textContent = 'Add at least one product.';
            return;
        }

        const amountPaid = document.getElementById('amountPaid').value;

        const response = await fetch(location.href, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify({
                items,
                customer_id: document.getElementById('customerId').value,
                discount: document.getElementById('discount').value,
                tax_rate: document.getElementById('taxRate').value,
                amount_paid: amountPaid,
                payments: [
                    {
                        method: 'cash',
                        amount: amountPaid
                    }
                ]
            })
        });

        const data = await response.json();

        if (data.success) {
            window.location.href = saleDetailUrlTemplate.replace(
                '00000000-0000-0000-0000-000000000000',
                data.sale_id
            );
        } else {
            document.getElementById('checkoutError').textContent
                = data.error || 'Unable to complete sale.';
        }
    };
}

document.addEventListener('DOMContentLoaded', initializePOS);
document.addEventListener('ajax:loaded', initializePOS);