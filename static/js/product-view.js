const GALLERY_VIEWS = ["вид спереди", "вид сбоку", "вид сзади"];
const productElement = document.getElementById("product");
const galleryImage = document.getElementById("gallery-image");
const galleryCaption = document.getElementById("gallery-caption");
const galleryThumbs = document.getElementById("gallery-thumbs");

function showView(button) {
  galleryImage.src = button.dataset.src;
  galleryImage.alt = button.dataset.alt;
  const view = button.dataset.view;
  galleryCaption.textContent = view.charAt(0).toUpperCase() + view.slice(1);
  galleryThumbs.querySelectorAll(".thumb").forEach((thumb) => {
    thumb.setAttribute("aria-pressed", String(thumb === button));
  });
}

galleryThumbs.addEventListener("click", (event) => {
  const button = event.target.closest(".thumb");
  if (button) showView(button);
});

function renderProduct(product, specRows) {
  setProductData(productElement, product);
  document.title = `${product.name} – Кремний`;
  document.getElementById("crumb-current").textContent = product.name;
  document.getElementById("product-category").textContent = `${product.category_name} · ${product.brand}`;
  document.getElementById("product-title").textContent = product.name;
  document.getElementById("product-short").textContent = product.short;
  document.getElementById("product-price").textContent = formatRub(product.price);
  const stock = document.getElementById("product-stock");
  stock.textContent = stockText(product.stock);
  stock.className = product.stock > 0 ? "stock" : "stock stock-none";
  document.getElementById("product-description").textContent = product.description;

  const cartButton = productElement.querySelector("[data-add-to-cart]");
  cartButton.disabled = product.stock === 0;
  cartButton.textContent = product.stock > 0 ? "В корзину" : "Нет в наличии";

  galleryThumbs.innerHTML = product.images.map((src, index) => `
    <li><button class="thumb" type="button" aria-pressed="false" aria-label="Показать: ${GALLERY_VIEWS[index]}"
      data-src="${escapeHtml(src)}" data-alt="${escapeHtml(product.name)}, ${GALLERY_VIEWS[index]}"
      data-view="${GALLERY_VIEWS[index]}"><img src="${escapeHtml(src)}" alt="" width="600" height="450"></button></li>`).join("");
  showView(galleryThumbs.querySelector(".thumb"));

  document.getElementById("spec-rows").innerHTML = specRows
    .map((row) => `<tr><th scope="row">${escapeHtml(row.label)}</th><td>${escapeHtml(row.value)}</td></tr>`)
    .join("");
  productElement.hidden = false;
  syncCompareButtons();
}

function renderSimilar(products) {
  const list = document.getElementById("similar-list");
  list.replaceChildren(...products.map((product) => createCard(product)));
  syncCompareButtons();
}
