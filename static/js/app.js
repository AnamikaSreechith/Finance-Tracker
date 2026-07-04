// ---------------- Sidebar tab switching ----------------
const navItems = document.querySelectorAll(".nav-item, .link[data-target]");
const sections = document.querySelectorAll(".section");
const placeholderTitle = document.getElementById("placeholderTitle");

function showSection(targetId, label) {
  sections.forEach((s) => s.classList.toggle("active", s.id === targetId));
  document.querySelectorAll(".nav-item").forEach((item) => {
    item.classList.toggle("active", item.dataset.target === targetId);
  });
  if (targetId === "section-placeholder" && label && placeholderTitle) {
    placeholderTitle.textContent = label;
  }
  window.scrollTo({ top: 0, behavior: "instant" in window ? "instant" : "auto" });
}

navItems.forEach((item) => {
  item.addEventListener("click", (e) => {
    e.preventDefault();
    showSection(item.dataset.target, item.dataset.label);
  });
});

// ---------------- Add Transaction modal ----------------
const addModal = document.getElementById("addModal");
const openBtn = document.getElementById("openAddModal");
const closeBtn = document.getElementById("closeAddModal");

if (openBtn) {
  openBtn.addEventListener("click", () => addModal.classList.remove("hidden"));
}
if (closeBtn) {
  closeBtn.addEventListener("click", () => addModal.classList.add("hidden"));
}
if (addModal) {
  addModal.addEventListener("click", (e) => {
    if (e.target === addModal) addModal.classList.add("hidden");
  });
}

// ---------------- Chart.js shared defaults ----------------
Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.color = "#8b90a0";

// ---------------- Expense donut chart + legend ----------------
fetch("/api/category-breakdown")
  .then((res) => res.json())
  .then((data) => {
    const canvas = document.getElementById("categoryChart");
    if (!canvas || !data.labels.length) return;

    new Chart(canvas, {
      type: "doughnut",
      data: {
        labels: data.labels,
        datasets: [
          {
            data: data.values,
            backgroundColor: data.colors,
            borderColor: "#ffffff",
            borderWidth: 3,
          },
        ],
      },
      options: {
        plugins: { legend: { display: false } },
        cutout: "68%",
      },
    });

    const legendList = document.getElementById("legendList");
    if (legendList) {
      legendList.innerHTML = data.labels
        .map((label, i) => {
          const pct = data.percents[i];
          const amount = data.values[i].toLocaleString("en-IN", {
            maximumFractionDigits: 0,
          });
          return `
            <li>
              <span class="dot" style="background:${data.colors[i]}"></span>
              <span class="legend-name">${label} <span style="color:#b3b6c0">(${pct}%)</span></span>
              <span class="legend-amount">₹${amount}</span>
            </li>`;
        })
        .join("");
    }
  })
  .catch((err) => console.error("Failed to load category data:", err));

// ---------------- Monthly trend bar chart ----------------
fetch("/api/monthly-trend")
  .then((res) => res.json())
  .then((data) => {
    const canvas = document.getElementById("trendChart");
    if (!canvas) return;

    new Chart(canvas, {
      type: "bar",
      data: {
        labels: data.labels,
        datasets: [
          {
            label: "Income",
            data: data.income,
            backgroundColor: "#22c08c",
            borderRadius: 4,
            barPercentage: 0.55,
          },
          {
            label: "Expenses",
            data: data.expense,
            backgroundColor: "#f1667e",
            borderRadius: 4,
            barPercentage: 0.55,
          },
        ],
      },
      options: {
        plugins: { legend: { display: false } },
        scales: {
          x: { grid: { display: false } },
          y: {
            grid: { color: "#f0f0f4" },
            beginAtZero: true,
            ticks: {
              callback: (value) => "₹" + value / 1000 + "k",
            },
          },
        },
      },
    });
  })
  .catch((err) => console.error("Failed to load monthly trend data:", err));
