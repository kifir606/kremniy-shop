const saveForm = document.getElementById("save-compare-form");
const saveResult = document.getElementById("save-compare-result");
let comparedIds = [];

async function loadComparison() {
  const ids = getCompare().map((item) => item.id);
  comparedIds = ids;
  saveForm.hidden = true;
  if (ids.length === 0) {
    renderComparison({ products: [], rows: [] });
    return;
  }
  showStatus(compareStatus, "Загружаем сравнение…", "info");
  try {
    const comparison = await apiRequest(`/api/compare?ids=${ids.join(",")}`);
    renderComparison(comparison);
    saveForm.hidden = comparison.products.length < 2;
  } catch (error) {
    compareScroll.hidden = true;
    showStatusHtml(compareStatus, `${escapeHtml(error.message)}. <button class="link-button" type="button"
      id="reset-compare">Очистить сравнение</button>`, "error");
  }
}

compareStatus.addEventListener("click", (event) => {
  if (event.target.id !== "reset-compare") return;
  saveCompare([]);
  loadComparison();
});

saveForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  showStatus(saveResult, "");
  const rules = {
    "compare-name": (value) => (value.length < 2 || value.length > 60 ? "Название – от 2 до 60 символов" : ""),
  };
  if (!validateForm(rules)) return;
  const button = saveForm.querySelector("[type=submit]");
  button.disabled = true;
  try {
    await apiRequest("/api/comparisons", {
      method: "POST",
      body: { name: document.getElementById("compare-name").value.trim(), product_ids: comparedIds },
    });
    showStatusHtml(saveResult, 'Сравнение сохранено. <a href="profile.html">Открыть в кабинете</a>', "ok");
    saveForm.reset();
  } catch (error) {
    if (error.status === 401) {
      showStatusHtml(saveResult, 'Чтобы сохранять сравнения, <a href="login.html">войдите или зарегистрируйтесь</a>.', "error");
    } else {
      showStatus(saveResult, error.message, "error");
    }
  } finally {
    button.disabled = false;
  }
});

clearErrorsOnInput(saveForm);

async function start() {
  const urlIds = idsFromUrl();
  if (urlIds && urlIds.length > 0) {
    try {
      const products = await apiRequest(`/api/products?ids=${urlIds.join(",")}`);
      const ordered = urlIds.map((id) => products.find((product) => product.id === id)).filter(Boolean);
      saveCompare(ordered
        .filter((product) => product.category === ordered[0].category)
        .map((product) => ({ id: product.id, category: product.category, categoryName: product.category_plural.toLowerCase() })));
      history.replaceState(null, "", "compare.html");
    } catch (error) {
      showStatus(compareStatus, error.message, "error");
    }
  }
  loadComparison();
}

start();
