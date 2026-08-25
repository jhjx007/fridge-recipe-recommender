const ownedIngredients = new Set();

function normalizeIngredient(name) {
  return name.trim().replace(/\s+/g, "");
}

function matchRecipes(owned, recipes) {
  const ownedSet = new Set([...owned].map(normalizeIngredient).filter(Boolean));
  if (ownedSet.size === 0) return [];

  return recipes
    .map((recipe) => {
      const required = recipe.ingredients.map(normalizeIngredient);
      const matched = required.filter((item) => ownedSet.has(item));
      const missing = recipe.ingredients.filter(
        (item) => !ownedSet.has(normalizeIngredient(item))
      );
      const matchRatio = required.length ? matched.length / required.length : 0;
      return { ...recipe, matchRatio, matched, missing };
    })
    .sort(
      (a, b) =>
        b.matchRatio - a.matchRatio ||
        a.time_min - b.time_min ||
        a.name.localeCompare(b.name, "ko")
    );
}

function renderOwned() {
  const list = document.getElementById("owned-list");
  const empty = document.getElementById("owned-empty");
  list.innerHTML = "";

  if (ownedIngredients.size === 0) {
    empty.hidden = false;
    return;
  }

  empty.hidden = true;
  [...ownedIngredients].forEach((item) => {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "chip chip-owned";
    chip.textContent = `${item} ×`;
    chip.addEventListener("click", () => {
      ownedIngredients.delete(item);
      render();
    });
    list.appendChild(chip);
  });
}

function renderQuick() {
  const wrap = document.getElementById("quick-list");
  wrap.innerHTML = "";
  COMMON_INGREDIENTS.forEach((ingredient) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "chip chip-quick";
    btn.textContent = ingredient;
    btn.disabled = ownedIngredients.has(ingredient);
    btn.addEventListener("click", () => {
      ownedIngredients.add(ingredient);
      render();
    });
    wrap.appendChild(btn);
  });
}

function renderResults() {
  const minMatch = Number(document.getElementById("min-match").value);
  document.getElementById("min-match-label").textContent = `${minMatch}%`;

  const resultsEl = document.getElementById("results");
  const notice = document.getElementById("results-notice");
  resultsEl.innerHTML = "";

  if (ownedIngredients.size === 0) {
    notice.hidden = false;
    notice.textContent = "왼쪽에서 재료를 먼저 추가해 주세요.";
    return;
  }

  const filtered = matchRecipes(ownedIngredients, RECIPES).filter(
    (recipe) => recipe.matchRatio * 100 >= minMatch
  );

  if (filtered.length === 0) {
    notice.hidden = false;
    notice.textContent = "조건에 맞는 요리가 없습니다. 매칭률을 낮춰 보세요.";
    return;
  }

  notice.hidden = true;
  filtered.forEach((recipe) => {
    const percent = Math.round(recipe.matchRatio * 100);
    const card = document.createElement("details");
    card.className = "recipe-card";
    card.open = percent >= 80;

    const badge =
      percent === 100 ? "✅ 바로 가능" : `🟡 ${percent}% 매칭`;
    const missingHtml = recipe.missing.length
      ? `<p class="missing"><strong>부족한 재료</strong> ${recipe.missing.join(", ")}</p>`
      : `<p class="ready">모든 재료가 준비되어 있습니다.</p>`;

    card.innerHTML = `
      <summary>
        <span class="recipe-name">${recipe.name}</span>
        <span class="badge">${badge}</span>
      </summary>
      <div class="recipe-body">
        <div class="meta">
          <span>⏱ ${recipe.time_min}분</span>
          <span>난이도 ${recipe.difficulty}</span>
          <span>매칭 ${percent}%</span>
        </div>
        <p><strong>필요 재료</strong> ${recipe.ingredients.join(", ")}</p>
        ${missingHtml}
        <ol>
          ${recipe.steps.map((step) => `<li>${step}</li>`).join("")}
        </ol>
      </div>
    `;
    resultsEl.appendChild(card);
  });
}

function addIngredient(raw) {
  const cleaned = raw.trim();
  if (!cleaned) return;
  ownedIngredients.add(cleaned);
}

function render() {
  renderOwned();
  renderQuick();
  renderResults();
}

document.getElementById("add-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const input = document.getElementById("ingredient-input");
  addIngredient(input.value);
  input.value = "";
  render();
});

document.getElementById("clear-btn").addEventListener("click", () => {
  ownedIngredients.clear();
  render();
});

document.getElementById("min-match").addEventListener("input", renderResults);

render();
