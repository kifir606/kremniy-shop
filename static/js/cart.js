async function loadCart() {
  const ids = Object.keys(getCart());
  if (ids.length === 0) {
    showStatus(cartStatus, "");
    renderCart([]);
    return;
  }
  try {
    const products = await apiRequest(`/api/products?ids=${ids.join(",")}`);
    renderCart(products);
  } catch (error) {
    showStatus(cartStatus, `Не удалось загрузить корзину: ${error.message}`, "error");
  }
}

orderForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  showStatus(orderResult, "");
  if (hasQuantityErrors() || !validateForm(orderRules)) return;
  const button = orderForm.querySelector("[type=submit]");
  button.disabled = true;
  try {
    const order = await apiRequest("/api/orders", { method: "POST", body: orderData() });
    saveCart({});
    renderCart([]);
    cartEmpty.hidden = true;
    showStatusHtml(cartStatus, `Заказ № ${order.id} оформлен, к оплате ${formatRub(order.total)}.
      Статус заказа – в <a href="profile.html">личном кабинете</a>.`, "ok");
    window.scrollTo({ top: 0, behavior: "smooth" });
  } catch (error) {
    if (error.status === 401) {
      showStatusHtml(orderResult, 'Чтобы оформить заказ, <a href="login.html">войдите или зарегистрируйтесь</a> – корзина сохранится.', "error");
    } else {
      showStatus(orderResult, error.message, "error");
      if (error.status === 409) loadCart();
    }
  } finally {
    button.disabled = false;
  }
});

loadCart();
