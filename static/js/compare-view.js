const compareTable = document.getElementById("compare-table");
const compareScroll = document.getElementById("compare-scroll");
const compareEmpty = document.getElementById("compare-empty");
const compareStatus = document.getElementById("compare-status");
const onlyDiff = document.getElementById("only-diff");

function renderComparison(comparison) {
  const { products, rows } = comparison;
  compareEmpty.hidden = products.length > 0;
  compareScroll.hidden = products.length === 0;
  if (products.length === 0) {
    compareStatus.textContent = "";
    compareStatus.className = "status";
    return;
  }
  if (products.length === 1) {
    compareStatus.className = "status status-info";
    compareStatus.innerHTML = `Добавьте ещё хотя бы одну модель категории «${escapeHtml(comparison.category_name)}» –
      <a href="catalog.html?category=${escapeHtml(products[0].category)}">выбрать в каталоге</a>.`;
  } else {
    compareStatus.textContent = "";
    compareStatus.className = "status";
  }

  compareTable.querySelector("caption").textContent =
    `${comparison.category_name}: сравнение ${products.length} ${pluralize(products.length, "модели", "моделей", "моделей")}`;

  const headRow = document.createElement("tr");
  headRow.innerHTML = '<th scope="col">Модель</th>';
  for (const product of products) {
    const cell = document.createElement("th");
    cell.scope = "col";
    cell.className = "compare-product";
    setProductData(cell, product);
    const cartButton = product.stock > 0
      ? '<button class="button button-small" type="button" data-add-to-cart>В корзину</button>'
      : '<button class="button button-small" type="button" disabled>Нет в наличии</button>';
    cell.innerHTML = `
      <img src="${escapeHtml(product.image)}" alt="${escapeHtml(product.name)}" width="600" height="450">
      <a href="product.html?id=${product.id}">${escapeHtml(product.name)}</a>
      <button class="link-button" type="button" data-remove-compare>Убрать</button>
      <div class="card-actions">${cartButton}</div>`;
    headRow.append(cell);
  }
  compareTable.tHead.replaceChildren(headRow);

  compareTable.tBodies[0].replaceChildren(...rows.map((row) => {
    const tr = document.createElement("tr");
    if (!row.differs) tr.className = "same";
    tr.innerHTML = `<th scope="row">${escapeHtml(row.label)}</th>` + row.values
      .map((value, index) => `<td${row.best[index] ? ' class="best"' : ""}>${escapeHtml(value)}</td>`)
      .join("");
    return tr;
  }));
  applyOnlyDiff();
}

function applyOnlyDiff() {
  const hideSame = onlyDiff.checked && compareTable.tHead.rows[0] && compareTable.tHead.rows[0].cells.length > 2;
  compareTable.querySelectorAll("tbody tr.same").forEach((row) => {
    row.hidden = hideSame;
  });
}

onlyDiff.addEventListener("change", applyOnlyDiff);

compareTable.addEventListener("click", (event) => {
  const button = event.target.closest("[data-remove-compare]");
  if (!button) return;
  const id = Number(button.closest("[data-id]").dataset.id);
  saveCompare(getCompare().filter((item) => item.id !== id));
  loadComparison();
});

document.getElementById("compare-clear").addEventListener("click", () => {
  saveCompare([]);
  loadComparison();
});

function idsFromUrl() {
  const raw = new URLSearchParams(window.location.search).get("ids");
  if (!raw) return null;
  return raw.split(",").map(Number).filter((id) => Number.isInteger(id) && id > 0).slice(0, COMPARE_LIMIT);
}
