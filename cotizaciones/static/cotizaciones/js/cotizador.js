document.addEventListener("DOMContentLoaded", function () {
    const container = document.getElementById("productos-container");
    const addButton = document.getElementById("agregar-producto");
    const totalForms = document.querySelector('input[name$="-TOTAL_FORMS"]');    
    const template = document.getElementById("empty-form-template");
    const productsElement = document.getElementById("productos-data");
    const products = JSON.parse(productsElement.textContent);

    const productMap = {};
    products.forEach(product => {
        productMap[String(product.id)] = product;
    });

    const iva = 19;

    function money(value) {
        return new Intl.NumberFormat("es-CL", {
            style: "currency",
            currency: "CLP",
            maximumFractionDigits: 0
        }).format(value);
    }

    function updateTotals() {
        let subtotalGeneral = 0;

        document.querySelectorAll(".quote-line").forEach(row => {
            const productSelect = row.querySelector('select[name$="-producto"]');
            const quantityInput = row.querySelector('input[name$="-cantidad"]');
            const deleteInput = row.querySelector('input[name$="-DELETE"]');
            const subtotalElement = row.querySelector("[data-line-subtotal]");

            if (!productSelect || !quantityInput || !subtotalElement) {
                return;
            }

            if (deleteInput && deleteInput.checked) {
                row.classList.add("is-deleted");
                subtotalElement.textContent = money(0);
                return;
            }

            row.classList.remove("is-deleted");

            const productId = productSelect.value;
            const quantity = Number(quantityInput.value) || 0;

            let price = 0;

            // Si no se cambió el producto de una cotización existente,
            // se conserva su precio histórico.
            if (
                productId &&
                productId === row.dataset.originalProduct
            ) {
                price = Number(row.dataset.originalPrice) || 0;
            } else if (productId && productMap[productId]) {
                price = Number(productMap[productId].precio);
            }

            const lineSubtotal = price * quantity;

            subtotalElement.textContent = money(lineSubtotal);
            subtotalGeneral += lineSubtotal;
        });

        const ivaAmount = subtotalGeneral * (iva / 100);
        const total = subtotalGeneral + ivaAmount;

        document.getElementById("preview-subtotal").textContent =
            money(subtotalGeneral);

        document.getElementById("preview-iva").textContent =
            money(ivaAmount);

        document.getElementById("preview-total").textContent =
            money(total);
    }

    function connectRow(row) {
        const productSelect = row.querySelector('select[name$="-producto"]');
        const quantityInput = row.querySelector('input[name$="-cantidad"]');
        const deleteInput = row.querySelector('input[name$="-DELETE"]');

        if (productSelect) {
            productSelect.addEventListener("change", updateTotals);
        }

        if (quantityInput) {
            quantityInput.addEventListener("input", updateTotals);
        }

        if (deleteInput) {
            deleteInput.addEventListener("change", updateTotals);
        }
    }

    addButton.addEventListener("click", function () {
        const index = Number(totalForms.value);
        const newForm = template.innerHTML.replaceAll("__prefix__", index);

        container.insertAdjacentHTML("beforeend", newForm);
        totalForms.value = index + 1;

        const rows = container.querySelectorAll(".quote-line");
        connectRow(rows[rows.length - 1]);

        updateTotals();
    });

    container.querySelectorAll(".quote-line").forEach(connectRow);

    updateTotals();
});