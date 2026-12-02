const CART_KEY = "kremniy-cart";
const COMPARE_KEY = "kremniy-compare";
const COMPARE_LIMIT = 3;
const MAX_PER_ITEM = 5;

function formatRub(value) {
  return `${Math.round(value).toLocaleString("ru-RU")} ₽`;
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = String(text);
  return div.innerHTML;
}

function pluralize(count, one, few, many) {
  const mod10 = count % 10;
  const mod100 = count % 100;
  if (mod10 === 1 && mod100 !== 11) return one;
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return few;
  return many;
}

function readStore(key, fallback) {
  try {
    const value = JSON.parse(localStorage.getItem(key));
    return value === null ? fallback : value;
  } catch (error) {
    return fallback;
  }
}

function writeStore(key, value) {
  localStorage.setItem(key, JSON.stringify(value));
  updateCounters();
}

function getCart() {
  const cart = readStore(CART_KEY, {});
  return typeof cart === "object" && !Array.isArray(cart) ? cart : {};
}

function saveCart(cart) {
  writeStore(CART_KEY, cart);
}

function getCompare() {
  const list = readStore(COMPARE_KEY, []);
  return Array.isArray(list) ? list.slice(0, COMPARE_LIMIT) : [];
}

function saveCompare(list) {
  writeStore(COMPARE_KEY, list);
  syncCompareButtons();
}

function updateCounters() {
  const cartCount = Object.values(getCart()).reduce((sum, quantity) => sum + quantity, 0);
  document.querySelectorAll("[data-cart-count]").forEach((badge) => {
    badge.textContent = cartCount;
  });
  document.querySelectorAll("[data-compare-count]").forEach((badge) => {
    badge.textContent = getCompare().length;
  });
}

function showToast(html) {
  let toast = document.getElementById("toast");
  if (!toast) {
    toast = document.createElement("p");
    toast.id = "toast";
    toast.className = "toast";
    toast.setAttribute("role", "status");
    document.body.append(toast);
  }
  toast.innerHTML = html;
  clearTimeout(showToast.timer);
  showToast.timer = setTimeout(() => {
    toast.textContent = "";
  }, 5000);
}

function addToCart(holder) {
  const { id, name } = holder.dataset;
  const stock = Number(holder.dataset.stock);
  const cart = getCart();
  const current = cart[id] || 0;
  const limit = Math.min(stock, MAX_PER_ITEM);
  if (current >= limit) {
    showToast(`Больше ${limit} шт. товара «${escapeHtml(name)}» добавить нельзя.`);
    return;
  }
  cart[id] = current + 1;
  saveCart(cart);
  showToast(`«${escapeHtml(name)}» в корзине: ${cart[id]} шт. <a href="cart.html">Перейти в корзину</a>`);
}

function toggleCompare(holder) {
  const id = Number(holder.dataset.id);
  const list = getCompare();
  if (list.some((item) => item.id === id)) {
    saveCompare(list.filter((item) => item.id !== id));
    showToast(`«${escapeHtml(holder.dataset.name)}» убран из сравнения.`);
    return;
  }
  if (list.length > 0 && list[0].category !== holder.dataset.category) {
    showToast(`Сравнивать можно только модели одной категории. В сравнении сейчас ${escapeHtml(list[0].categoryName)}:
      <a href="compare.html">откройте сравнение</a> и очистите его.`);
    return;
  }
  if (list.length >= COMPARE_LIMIT) {
    showToast(`В сравнении уже ${COMPARE_LIMIT} модели – уберите одну, чтобы добавить новую. <a href="compare.html">Открыть сравнение</a>`);
    return;
  }
  list.push({ id, category: holder.dataset.category, categoryName: holder.dataset.categoryName });
  saveCompare(list);
  const left = list.length < 2 ? " Добавьте ещё хотя бы одну модель." : "";
  showToast(`«${escapeHtml(holder.dataset.name)}» добавлен к сравнению.${left} <a href="compare.html">Открыть сравнение</a>`);
}

function syncCompareButtons() {
  const ids = getCompare().map((item) => item.id);
  document.querySelectorAll("[data-toggle-compare]").forEach((button) => {
    const holder = button.closest("[data-id]");
    if (!holder) return;
    const active = ids.includes(Number(holder.dataset.id));
    button.setAttribute("aria-pressed", String(active));
    button.textContent = active ? "✓ В сравнении" : "Сравнить";
  });
}

function setProductData(element, product) {
  Object.assign(element.dataset, {
    id: product.id,
    category: product.category,
    categoryName: product.category_plural.toLowerCase(),
    name: product.name,
    brand: product.brand,
    price: product.price,
    stock: product.stock,
  });
}

function stockText(stock) {
  return stock > 0 ? `В наличии: ${stock} шт.` : "Нет в наличии";
}

function createCard(product, heading = "h3") {
  const item = document.createElement("li");
  setProductData(item, product);
  const link = `product.html?id=${product.id}`;
  const tags = product.tags.map((tag) => `<li>${escapeHtml(tag)}</li>`).join("");
  const cartButton = product.stock > 0
    ? '<button class="button button-small" type="button" data-add-to-cart>В корзину</button>'
    : '<button class="button button-small" type="button" data-add-to-cart disabled>Нет в наличии</button>';
  item.innerHTML = `
    <article class="card">
      <img src="${escapeHtml(product.image)}" alt="${escapeHtml(product.category_name)} ${escapeHtml(product.name)}"
        width="600" height="450" loading="lazy">
      <div class="card-body">
        <p class="card-category">${escapeHtml(product.category_name)} · ${escapeHtml(product.brand)}</p>
        <${heading}><a href="${link}">${escapeHtml(product.name)}</a></${heading}>
        <ul class="tags" aria-label="Основные характеристики">${tags}</ul>
        <p class="${product.stock > 0 ? "stock" : "stock stock-none"}">${stockText(product.stock)}</p>
        <p class="price">${formatRub(product.price)}</p>
        <div class="card-actions">
          ${cartButton}
          <button class="button button-small button-ghost" type="button" data-toggle-compare aria-pressed="false">Сравнить</button>
        </div>
      </div>
    </article>`;
  return item;
}

document.addEventListener("click", (event) => {
  const cartButton = event.target.closest("[data-add-to-cart]");
  const compareButton = event.target.closest("[data-toggle-compare]");
  const button = cartButton || compareButton;
  if (!button) return;
  const holder = button.closest("[data-id]");
  if (!holder) return;
  if (cartButton) addToCart(holder);
  else toggleCompare(holder);
});

updateCounters();
syncCompareButtons();

function formatValue(value, unit) {
  if (value === null || value === undefined) return "—";
  const text = typeof value === "number" ? value.toLocaleString("ru-RU") : value;
  if (!unit) return text;
  return unit === "″" ? `${text}″` : `${text} ${unit}`;
}

function showStatus(element, text, type = "") {
  element.className = type ? `status status-${type}` : "status";
  element.textContent = text;
}

function showStatusHtml(element, html, type = "") {
  element.className = type ? `status status-${type}` : "status";
  element.innerHTML = html;
}
