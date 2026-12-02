const profileStatus = document.getElementById("profile-status");
const ordersList = document.getElementById("orders-list");
const comparisonsList = document.getElementById("comparisons-list");

function formatDate(value) {
  return new Date(`${value.replace(" ", "T")}Z`).toLocaleString("ru-RU", { dateStyle: "long", timeStyle: "short" });
}

function renderOrders(orders) {
  document.getElementById("orders-empty").hidden = orders.length > 0;
  ordersList.innerHTML = orders.map((order) => {
    const items = order.items.map((item) => `<li><a href="product.html?id=${item.id}">${escapeHtml(item.name)}</a> –
      ${item.quantity} шт. × ${formatRub(item.price)}</li>`).join("");
    const delivery = order.delivery_method === "pickup"
      ? "Самовывоз из магазина"
      : `Курьер: ${escapeHtml(order.address)} (≈ ${order.distance_km.toLocaleString("ru-RU")} км),
         ${order.delivery_cost === 0 ? "бесплатно" : formatRub(order.delivery_cost)}`;
    return `
      <li class="profile-item">
        <h3>Заказ № ${order.id} <span class="order-status">${escapeHtml(order.status)}</span>
          <small>${formatDate(order.created_at)}</small></h3>
        <ul>${items}</ul>
        <p>${delivery}. Получатель: ${escapeHtml(order.customer_name)}, ${escapeHtml(order.phone)}.</p>
        <p><strong>Итого: ${formatRub(order.total)}</strong></p>
      </li>`;
  }).join("");
}

function renderComparisons(comparisons) {
  document.getElementById("comparisons-empty").hidden = comparisons.length > 0;
  comparisonsList.innerHTML = comparisons.map((comparison) => {
    const ids = comparison.products.map((product) => product.id).join(",");
    const names = comparison.products.map((product) => `<li>${escapeHtml(product.name)} – ${formatRub(product.price)}</li>`).join("");
    return `
      <li class="profile-item" data-comparison-id="${comparison.id}">
        <h3>${escapeHtml(comparison.name)} <small>${escapeHtml(comparison.category_name)} · ${formatDate(comparison.created_at)}</small></h3>
        <ul>${names}</ul>
        <div class="card-actions">
          <a class="button button-small" href="compare.html?ids=${ids}">Открыть сравнение</a>
          <button class="button button-small button-ghost" type="button" data-delete-comparison>Удалить</button>
        </div>
      </li>`;
  }).join("");
}

async function loadProfile() {
  try {
    const user = await apiRequest("/api/auth/me");
    document.getElementById("profile-info").textContent = `${user.name}, ${user.email}`;
    const [orders, comparisons] = await Promise.all([apiRequest("/api/orders"), apiRequest("/api/comparisons")]);
    renderOrders(orders);
    renderComparisons(comparisons);
  } catch (error) {
    if (error.status === 401) {
      window.location.href = "login.html";
      return;
    }
    showStatus(profileStatus, error.message, "error");
  }
}

comparisonsList.addEventListener("click", async (event) => {
  const button = event.target.closest("[data-delete-comparison]");
  if (!button) return;
  const item = button.closest("[data-comparison-id]");
  button.disabled = true;
  try {
    await apiRequest(`/api/comparisons/${item.dataset.comparisonId}`, { method: "DELETE" });
    item.remove();
    document.getElementById("comparisons-empty").hidden = comparisonsList.children.length > 0;
    showStatus(profileStatus, "Сравнение удалено.", "ok");
  } catch (error) {
    showStatus(profileStatus, error.message, "error");
    button.disabled = false;
  }
});

document.getElementById("logout-button").addEventListener("click", async () => {
  try {
    await apiRequest("/api/auth/logout", { method: "POST" });
  } finally {
    window.location.href = "index.html";
  }
});

loadProfile();
