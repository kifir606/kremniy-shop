const filterForm = document.getElementById("filter-form");
const catalogList = document.getElementById("catalog-list");
const catalogCount = document.getElementById("catalog-count");
const catalogStatus = document.getElementById("catalog-status");
const sortSelect = document.getElementById("sort-select");
const brandSelect = document.getElementById("filter-brand");

const priceRule = (value) => {
  if (value === "") return "";
  const number = Number(value);
  if (!Number.isInteger(number) || number < 0) return "Введите целое неотрицательное число";
  if (number > 1000000) return "Не больше 1 000 000 ₽";
  return "";
};

const filterRules = {
  "filter-min-price": priceRule,
  "filter-max-price": (value) => {
    const error = priceRule(value);
    if (error) return error;
    const min = document.getElementById("filter-min-price").value.trim();
    if (value !== "" && min !== "" && Number(min) > Number(value)) return "Цена «до» меньше цены «от»";
    return "";
  },
  "filter-query": (value) => (value.length === 1 ? "Введите хотя бы 2 символа" : ""),
};

function buildQuery() {
  const params = new URLSearchParams();
  const values = {
    category: filterForm.elements.category.value,
    brand: brandSelect.value,
    min_price: document.getElementById("filter-min-price").value.trim(),
    max_price: document.getElementById("filter-max-price").value.trim(),
    q: document.getElementById("filter-query").value.trim(),
  };
  for (const [key, value] of Object.entries(values)) {
    if (value) params.set(key, value);
  }
  if (document.getElementById("filter-in-stock").checked) params.set("in_stock", "true");
  params.set("sort", sortSelect.value);
  return params;
}

async function loadCatalog() {
  showStatus(catalogStatus, "Загружаем каталог…", "info");
  try {
    const products = await apiRequest(`/api/products?${buildQuery()}`);
    catalogList.replaceChildren(...products.map((product) => createCard(product, "h2")));
    syncCompareButtons();
    catalogCount.textContent = `Найдено: ${products.length} ${pluralize(products.length, "товар", "товара", "товаров")}`;
    if (products.length === 0) showStatus(catalogStatus, "Ничего не найдено. Измените условия подбора.", "info");
    else showStatus(catalogStatus, "");
  } catch (error) {
    catalogCount.textContent = "Найдено: —";
    showStatus(catalogStatus, error.message, "error");
  }
}

async function loadFilterOptions() {
  const startCategory = new URLSearchParams(window.location.search).get("category");
  try {
    const [categories, brands] = await Promise.all([apiRequest("/api/categories"), apiRequest("/api/brands")]);
    const chips = document.getElementById("category-chips");
    for (const category of categories) {
      const label = document.createElement("label");
      label.className = "chip";
      label.innerHTML = `<input type="radio" name="category" value="${escapeHtml(category.slug)}">
        <span>${escapeHtml(category.name)}</span>`;
      if (category.slug === startCategory) label.querySelector("input").checked = true;
      chips.append(label);
    }
    for (const brand of brands) brandSelect.add(new Option(brand, brand));
  } catch (error) {
    showStatus(catalogStatus, error.message, "error");
  }
}

filterForm.addEventListener("submit", (event) => {
  event.preventDefault();
  if (validateForm(filterRules)) loadCatalog();
});

filterForm.addEventListener("change", (event) => {
  if (event.target.type === "radio" || event.target.type === "checkbox" || event.target.tagName === "SELECT") {
    if (validateForm(filterRules)) loadCatalog();
  }
});

filterForm.addEventListener("reset", () => {
  setTimeout(() => {
    Object.keys(filterRules).forEach((id) => showFieldError(document.getElementById(id), ""));
    loadCatalog();
  });
});

sortSelect.addEventListener("change", () => {
  if (validateForm(filterRules)) loadCatalog();
});
clearErrorsOnInput(filterForm);

loadFilterOptions().then(loadCatalog);
