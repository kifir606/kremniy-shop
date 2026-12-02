const featuredList = document.getElementById("featured-list");
const featuredStatus = document.getElementById("featured-status");
const categoryList = document.getElementById("category-list");
const categoryStatus = document.getElementById("category-status");

async function loadCategories() {
  try {
    const categories = await apiRequest("/api/categories");
    categoryList.innerHTML = categories.map((category) => `
      <li>
        <a class="category-tile" href="catalog.html?category=${escapeHtml(category.slug)}">
          <div>
            <h3>${escapeHtml(category.name)}</h3>
            <p>${category.product_count} ${pluralize(category.product_count, "модель", "модели", "моделей")}
              от ${formatRub(category.min_price)}</p>
          </div>
          <img src="${escapeHtml(category.image)}" alt="" width="600" height="450">
        </a>
      </li>`).join("");
    showStatus(categoryStatus, "");
  } catch (error) {
    showStatus(categoryStatus, error.message, "error");
  }
}

async function loadFeatured() {
  try {
    const products = await apiRequest("/api/products?featured=true");
    featuredList.replaceChildren(...products.map((product) => createCard(product)));
    syncCompareButtons();
    showStatus(featuredStatus, "");
  } catch (error) {
    showStatus(featuredStatus, `Не удалось загрузить товары: ${error.message}`, "error");
  }
}

loadCategories();
loadFeatured();
