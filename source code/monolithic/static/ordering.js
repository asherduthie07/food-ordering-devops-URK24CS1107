const find = (selector) => document.querySelector(selector);
const menu = JSON.parse(find("#menu-data").textContent);
const money = new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
});

function readStorage(key, fallback) {
    try {
        return JSON.parse(localStorage.getItem(key)) ?? fallback;
    } catch {
        return fallback;
    }
}

function saveStorage(key, value) {
    try {
        localStorage.setItem(key, JSON.stringify(value));
    } catch {
        // The order can still be completed when browser storage is disabled.
    }
}

const cart = new Map(Object.entries(readStorage("counter-cart", {}))
    .filter(([id, quantity]) => menu[id] && Number.isInteger(quantity) && quantity > 0 && quantity <= 99));
const orderIds = readStorage("counter-orders", []);
const cartItems = find("#cart-items");
const checkout = find("#checkout-dialog");
const orders = find("#order-dialog");
const orderContent = find("#order-content");
const checkoutForm = find("#checkout-form");
let checkoutKey = null;

function showMessage(selector, text = "") {
    const message = find(selector);
    message.textContent = text;
    message.hidden = !text;
}

function renderCart() {
    cartItems.replaceChildren();
    let count = 0;
    let total = 0;
    for (const [id, quantity] of cart) {
        const item = menu[id];
        const line = find("#cart-line").content.cloneNode(true);
        const decrease = line.querySelector(".decrease");
        const increase = line.querySelector(".increase");
        line.querySelector(".line-name").textContent = item.name;
        line.querySelector(".line-total").textContent = money.format(item.price * quantity);
        line.querySelector(".quantity").textContent = quantity;
        decrease.setAttribute("aria-label", `Remove one ${item.name}`);
        increase.setAttribute("aria-label", `Add one ${item.name}`);
        decrease.dataset.id = id;
        increase.dataset.id = id;
        increase.disabled = quantity === 99;
        cartItems.append(line);
        count += quantity;
        total += item.price * quantity;
    }
    find("#cart-count").textContent = count;
    find("#empty-cart").hidden = count > 0;
    find("#cart-total").textContent = money.format(total);
    find("#open-checkout").disabled = count === 0;
    find("#place-order").textContent = `Place order · ${money.format(total)}`;
    document.querySelectorAll("[data-add]").forEach((button) => {
        button.disabled = cart.get(button.dataset.add) === 99;
    });
    saveStorage("counter-cart", Object.fromEntries(cart));
}

function changeQuantity(id, change) {
    const quantity = (cart.get(id) ?? 0) + change;
    if (quantity > 99) return;
    if (quantity > 0) cart.set(id, quantity);
    else cart.delete(id);
    checkoutKey = null;
    renderCart();
    find("#cart-update").textContent = `${menu[id].name} quantity ${quantity}`;
}

async function request(url, method = "GET", data) {
    const options = { method };
    if (data) {
        options.headers = { "Content-Type": "application/json" };
        options.body = JSON.stringify(data);
    }
    const response = await fetch(url, options);
    const result = await response.json().catch(() => null);
    if (!response.ok || !result) {
        throw new Error(result?.error ?? "Something went wrong. Please try again.");
    }
    return result;
}

function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (className) node.className = className;
    return node;
}

function button(text, className, action) {
    const control = element("button", text, className);
    control.type = "button";
    control.addEventListener("click", action);
    return control;
}

function showOrders() {
    showMessage("#order-message");
    find("#order-heading").textContent = "My orders";
    orderContent.replaceChildren();
    if (!orders.open) orders.showModal();
    if (!orderIds.length) {
        orderContent.append(element("p", "Your orders will appear here.", "muted"));
        return;
    }
    for (const id of orderIds) {
        const entry = element("div", "", "order-entry");
        entry.append(element("strong", `Order #${id}`));
        entry.append(button("View receipt", "add-button", () => openReceipt(id)));
        orderContent.append(entry);
    }
}

async function openReceipt(id) {
    showMessage("#order-message");
    find("#order-heading").textContent = `Order #${id}`;
    orderContent.replaceChildren(element("p", "Loading receipt…", "muted"));
    if (!orders.open) orders.showModal();
    try {
        const order = await request(`/bill/${id}`);
        renderReceipt(id, order);
    } catch (error) {
        orderContent.replaceChildren(button("All orders", "add-button", showOrders));
        showMessage("#order-message", error.message);
    }
}

function renderReceipt(id, order) {
    const items = element("ul", "", "receipt-items");
    const lines = order.items ?? [{ name: order.food, quantity: order.quantity }];
    for (const item of lines) {
        const row = element("li");
        const amount = item.price === undefined ? order.total : item.price * item.quantity;
        row.append(element("span", `${item.quantity} × ${item.name}`), element("span", money.format(amount)));
        items.append(row);
    }
    const phase = order.payment === "Pending" ? "Payment pending" : order.status;
    const status = element("p", phase);
    status.setAttribute("role", "status");
    const actions = element("div", "", "receipt-actions");
    if (order.payment === "Pending") {
        addOrderAction(actions, "Pay (simulated)", `/payment/${id}`, id);
    } else if (order.status === "Order Placed") {
        addOrderAction(actions, "Simulate dispatch", `/delivery/${id}`, id);
    }
    actions.append(button("All orders", "add-button", showOrders));
    orderContent.replaceChildren(status, items, element("p", `Total ${money.format(order.total)} · ${order.payment}`), actions);
}

function addOrderAction(actions, label, url, id) {
    const control = button(label, "primary", async () => {
        control.disabled = true;
        showMessage("#order-message");
        try {
            await request(url, "POST");
            if (control.isConnected && orders.open) await openReceipt(id);
        } catch (error) {
            if (control.isConnected) showMessage("#order-message", error.message);
        } finally {
            control.disabled = false;
        }
    });
    actions.append(control);
}

document.querySelectorAll("[data-add]").forEach((control) => {
    control.addEventListener("click", () => changeQuantity(control.dataset.add, 1));
});
cartItems.addEventListener("click", (event) => {
    const control = event.target.closest("button[data-id]");
    if (!control) return;
    const change = control.classList.contains("increase") ? 1 : -1;
    changeQuantity(control.dataset.id, change);
    const replacement = cartItems.querySelector(`.${change === 1 ? "increase" : "decrease"}[data-id="${control.dataset.id}"]`);
    if (replacement && !replacement.disabled) replacement.focus();
    else if (replacement) replacement.parentElement.querySelector(".decrease").focus();
    else document.querySelector(`[data-add="${control.dataset.id}"]`).focus();
});

find("#open-orders").addEventListener("click", showOrders);
find("#open-checkout").addEventListener("click", () => {
    showMessage("#checkout-message");
    checkout.showModal();
});
document.querySelectorAll("[data-close]").forEach((control) => {
    control.addEventListener("click", () => {
        if (control.closest("dialog") === checkout && find("#place-order").disabled) return;
        control.closest("dialog").close();
    });
});
checkout.addEventListener("cancel", (event) => {
    if (find("#place-order").disabled) event.preventDefault();
});
checkoutForm.addEventListener("input", () => { checkoutKey = null; });
checkoutForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const submit = find("#place-order");
    if (submit.disabled || !cart.size) return;
    const details = Object.fromEntries(new FormData(checkoutForm));
    const items = Array.from(cart, ([id, quantity]) => ({ food_id: Number(id), quantity }));
    checkoutKey ??= crypto.randomUUID();
    submit.disabled = true;
    const fields = checkoutForm.querySelectorAll("input, textarea");
    fields.forEach((field) => { field.readOnly = true; });
    showMessage("#checkout-message");
    try {
        const { order_id: id } = await request("/checkout", "POST", {
            ...details, items, checkout_key: checkoutKey,
        });
        if (!orderIds.includes(id)) orderIds.unshift(id);
        saveStorage("counter-orders", orderIds);
        checkoutKey = null;
        cart.clear();
        renderCart();
        checkout.close();
        await openReceipt(id);
    } catch (error) {
        showMessage("#checkout-message", error.message);
    } finally {
        fields.forEach((field) => { field.readOnly = false; });
        submit.disabled = false;
    }
});

renderCart();
