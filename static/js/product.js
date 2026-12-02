const productStatus = document.getElementById("product-status");

async function loadProduct() {
  const id = new URLSearchParams(window.location.search).get("id");
  if (!id || !/^\d+$/.test(id)) {
    showStatusHtml(productStatus, 'Товар не выбран. <a href="catalog.html">Перейти в каталог</a>', "error");
    return;
  }
  try {
    const product = await apiRequest(`/api/products/${id}`);
    renderProduct(product, product.spec_rows);
    showStatus(productStatus, "");
    const similar = await apiRequest(`/api/products?category=${encodeURIComponent(product.category)}`);
    renderSimilar(similar.filter((item) => item.id !== product.id).slice(0, 3));
  } catch (error) {
    document.getElementById("crumb-current").textContent = "Товар не найден";
    showStatusHtml(productStatus, `${escapeHtml(error.message)}. <a href="catalog.html">Вернуться в каталог</a>`, "error");
  }
}

loadProduct();
