const cartList = document.getElementById("cart-list");
const cartEmpty = document.getElementById("cart-empty");
const cartStatus = document.getElementById("cart-status");
const checkoutSection = document.getElementById("checkout");
const orderForm = document.getElementById("order-form");
const addressBlock = document.getElementById("address-block");
const addressInput = document.getElementById("order-address");
const addressButton = document.getElementById("address-check");
const deliveryStatus = document.getElementById("delivery-status");
const orderResult = document.getElementById("order-result");

let cartItems = [];
let deliveryPlace = null;

function maxQuantity(product) {
  return Math.min(MAX_PER_ITEM, product.stock);
}

function itemsTotal() {
  return cartItems.reduce((sum, item) => sum + item.product.price * item.quantity, 0);
}

function deliveryMethod() {
  return orderForm.elements.delivery.value;
}

function currentDeliveryCost() {
  if (deliveryMethod() === "pickup") return 0;
  return deliveryPlace ? deliveryCost(deliveryPlace.distance, itemsTotal()) : null;
}

function updateSummary() {
  const count = cartItems.reduce((sum, item) => sum + item.quantity, 0);
  const delivery = currentDeliveryCost();
  document.getElementById("summary-count").textContent = `${count} шт.`;
  document.getElementById("summary-items").textContent = formatRub(itemsTotal());
  document.getElementById("summary-delivery").textContent =
    delivery === null ? "укажите адрес" : delivery === 0 ? "бесплатно" : formatRub(delivery);
  document.getElementById("summary-total").textContent = formatRub(itemsTotal() + (delivery || 0));
}

function renderCart(products) {
  const cart = getCart();
  const removed = [];
  cartItems = [];
  for (const [id, quantity] of Object.entries(cart)) {
    const product = products.find((item) => item.id === Number(id));
    if (!product || product.stock === 0) {
      removed.push(product ? product.name : `товар № ${id}`);
      delete cart[id];
      continue;
    }
    cartItems.push({ product, quantity: Math.min(quantity, maxQuantity(product)) });
    cart[id] = Math.min(quantity, maxQuantity(product));
  }
  saveCart(cart);

  if (removed.length > 0) {
    cartStatus.className = "status status-info";
    cartStatus.textContent = `Из корзины убраны товары, которых нет в наличии: ${removed.join(", ")}.`;
  } else {
    cartStatus.className = "status";
    cartStatus.textContent = "";
  }

  cartList.innerHTML = cartItems.map(({ product, quantity }) => `
    <li class="cart-item" data-id="${product.id}">
      <img src="${escapeHtml(product.image)}" alt="${escapeHtml(product.name)}" width="600" height="450">
      <div>
        <h3><a href="product.html?id=${product.id}">${escapeHtml(product.name)}</a></h3>
        <p>${formatRub(product.price)} за шт. · ${stockText(product.stock)}</p>
      </div>
      <p class="cart-item-total" data-item-total>${formatRub(product.price * quantity)}</p>
      <div class="qty">
        <label for="qty-${product.id}">Количество</label>
        <input type="number" id="qty-${product.id}" min="1" max="${maxQuantity(product)}" value="${quantity}" inputmode="numeric">
        <button class="link-button" type="button" data-remove-item>Удалить</button>
        <p class="field-error" id="qty-${product.id}-error"></p>
      </div>
    </li>`).join("");

  const hasItems = cartItems.length > 0;
  cartList.hidden = !hasItems;
  cartEmpty.hidden = hasItems;
  checkoutSection.hidden = !hasItems;
  updateSummary();
}

function quantityError(value, max) {
  if (value === "") return "Укажите количество";
  const number = Number(value);
  if (!Number.isInteger(number) || number < 1) return "Целое число от 1";
  if (number > max) return `Доступно не больше ${max} шт.`;
  return "";
}

cartList.addEventListener("input", (event) => {
  const input = event.target;
  if (input.type !== "number") return;
  const row = input.closest("[data-id]");
  const item = cartItems.find((entry) => entry.product.id === Number(row.dataset.id));
  const error = quantityError(input.value.trim(), maxQuantity(item.product));
  showFieldError(input, error);
  if (error) return;
  item.quantity = Number(input.value);
  const cart = getCart();
  cart[item.product.id] = item.quantity;
  saveCart(cart);
  row.querySelector("[data-item-total]").textContent = formatRub(item.product.price * item.quantity);
  updateSummary();
});

cartList.addEventListener("click", (event) => {
  if (!event.target.closest("[data-remove-item]")) return;
  const id = Number(event.target.closest("[data-id]").dataset.id);
  const cart = getCart();
  delete cart[id];
  saveCart(cart);
  renderCart(cartItems.map((item) => item.product));
});

orderForm.addEventListener("change", (event) => {
  if (event.target.name !== "delivery") return;
  addressBlock.hidden = deliveryMethod() !== "courier";
  updateSummary();
});

addressInput.addEventListener("input", () => {
  if (!deliveryPlace) return;
  deliveryPlace = null;
  showStatus(deliveryStatus, "");
  updateSummary();
});

const addressRule = (value) => {
  if (deliveryMethod() !== "courier") return "";
  if (value.length < 5) return "Укажите адрес: город, улицу и дом";
  return "";
};

async function checkAddress() {
  deliveryPlace = null;
  updateSummary();
  if (!validateForm({ "order-address": addressRule })) return;
  addressButton.disabled = true;
  showStatus(deliveryStatus, "Ищем адрес…", "info");
  try {
    const place = await findAddress(addressInput.value.trim());
    if (!place) {
      showStatus(deliveryStatus, "Адрес не найден. Уточните его: город, улица, номер дома.", "error");
    } else if (place.distance > DELIVERY_RULES.maxKm) {
      showStatus(deliveryStatus, `До адреса ≈ ${place.distance.toLocaleString("ru-RU")} км по прямой, а курьер возит не дальше
        ${DELIVERY_RULES.maxKm} км. Выберите самовывоз.`, "error");
    } else {
      deliveryPlace = place;
      const cost = deliveryCost(place.distance, itemsTotal());
      showStatusHtml(deliveryStatus, `Найдено: ${escapeHtml(place.label)}.<br>≈ ${place.distance.toLocaleString("ru-RU")} км от
        магазина по прямой, доставка – ${cost === 0 ? "бесплатно" : formatRub(cost)}.
        <a href="${mapLink(place)}">Показать на карте</a>`, "ok");
    }
  } catch (error) {
    showStatus(deliveryStatus, error.message, "error");
  } finally {
    addressButton.disabled = false;
    updateSummary();
  }
}

addressButton.addEventListener("click", checkAddress);

const orderRules = {
  "order-name": (value) => (value.length < 2 || value.length > 50 ? "Имя – от 2 до 50 символов" : ""),
  "order-phone": (value) => {
    if (!value) return "Укажите телефон";
    return /^(\+7|8)[\s-]?\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}$/.test(value)
      ? "" : "Телефон в формате +7 900 123-45-67";
  },
  "order-address": (value) => {
    const error = addressRule(value);
    if (error) return error;
    if (deliveryMethod() === "courier" && !deliveryPlace) return "Нажмите «Рассчитать доставку», чтобы проверить адрес";
    return "";
  },
  "order-comment": (value) => (value.length > 500 ? "Не больше 500 символов" : ""),
};

function orderData() {
  const courier = deliveryMethod() === "courier";
  return {
    customer_name: document.getElementById("order-name").value.trim(),
    phone: document.getElementById("order-phone").value.trim(),
    delivery_method: deliveryMethod(),
    address: courier ? addressInput.value.trim() : null,
    lat: courier ? deliveryPlace.lat : null,
    lon: courier ? deliveryPlace.lon : null,
    comment: document.getElementById("order-comment").value.trim(),
    items: cartItems.map((item) => ({ product_id: item.product.id, quantity: item.quantity })),
  };
}

function hasQuantityErrors() {
  const invalid = cartList.querySelector('[aria-invalid="true"]');
  if (invalid) invalid.focus();
  return Boolean(invalid);
}

clearErrorsOnInput(orderForm);
