// Expense Tracker frontend logic
// Talks to the Flask API with fetch(): load expenses, add one, delete one.

const API_URL = "http://127.0.0.1:5000";

// Shorthand for grabbing elements by id
const $ = (id) => document.getElementById(id);

// Show a small status message under the table (e.g. errors)
function showMessage(text) {
  $("message").textContent = text;
}

// ---------- Load and display all expenses ----------

async function loadExpenses() {
  // fetch() sends a GET request to /expenses and returns a promise
  const response = await fetch(`${API_URL}/expenses`);

  // The server might be down - handle that instead of crashing
  if (!response.ok) {
    showMessage("Could not load expenses. Is the Flask server running?");
    return;
  }

  // response.json() parses the JSON body into a JavaScript array
  const expenses = await response.json();
  const tbody = $("expense-rows");
  tbody.innerHTML = ""; // clear the table before re-drawing it

  if (expenses.length === 0) {
    tbody.innerHTML =
      '<tr class="empty-row"><td colspan="5">No expenses yet. Add your first one above!</td></tr>';
  }

  // Loop over the expenses and build a table row for each one
  for (const expense of expenses) {
    const row = document.createElement("tr");

    row.innerHTML = `
      <td>${expense.title}</td>
      <td class="amount">₹${Number(expense.amount).toFixed(2)}</td>
      <td>${expense.category}</td>
      <td>${expense.date}</td>
      <td><button class="delete-btn" data-id="${expense.id}">Delete</button></td>
    `;

    tbody.appendChild(row);
  }

  // One click listener on the table handles every delete button
  tbody.querySelectorAll(".delete-btn").forEach((button) => {
    button.addEventListener("click", () => deleteExpense(button.dataset.id));
  });
}

// ---------- Load and display the total (SQL SUM on the server) ----------

async function loadTotal() {
  const response = await fetch(`${API_URL}/expenses/total`);
  if (!response.ok) return;

  const data = await response.json();
  $("total").textContent = `₹${Number(data.total).toFixed(2)}`;
}

// ---------- Load and display spending grouped by month ----------

async function loadMonthlySummary() {
  // Ask the API for totals grouped by month (SQL GROUP BY on the server)
  const response = await fetch(`${API_URL}/expenses/monthly`);
  if (!response.ok) return;

  const months = await response.json();
  const tbody = $("monthly-rows");
  tbody.innerHTML = "";

  if (months.length === 0) {
    tbody.innerHTML =
      '<tr class="empty-row"><td colspan="3">Nothing yet.</td></tr>';
  }

  for (const entry of months) {
    const row = document.createElement("tr");

    // entry.month looks like "2026-12" - turn it into "December 2026"
    const [year, month] = entry.month.split("-");
    const monthName = new Date(year, month - 1).toLocaleString("en-US", {
      month: "long",
    });

    row.innerHTML = `
      <td>${monthName} ${year}</td>
      <td>${entry.count}</td>
      <td class="amount">${Number(entry.total).toFixed(2)}</td>
    `;

    tbody.appendChild(row);
  }
}

// ---------- Add a new expense (form submit) ----------

async function addExpense(event) {
  event.preventDefault(); // stop the browser reloading the page

  // Collect the form values into one object
  const newExpense = {
    title: $("title").value.trim(),
    amount: parseFloat($("amount").value),
    category: $("category").value,
    date: $("date").value,
  };

  // POST the object as JSON to the API
  const response = await fetch(`${API_URL}/expenses`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(newExpense),
  });

  if (!response.ok) {
    showMessage("Could not save the expense. Please try again.");
    return;
  }

  event.target.reset(); // clear the form
  showMessage("Expense added.");
  await refreshAll();
}

// ---------- Delete an expense by id ----------

async function deleteExpense(id) {
  const response = await fetch(`${API_URL}/expenses/${id}`, {
    method: "DELETE",
  });

  if (!response.ok) {
    showMessage("Could not delete the expense. Please try again.");
    return;
  }

  showMessage("Expense deleted.");
  await refreshAll();
}

// ---------- Wire everything up when the page loads ----------

// Reload the table, monthly summary, and total after any change
async function refreshAll() {
  await loadExpenses();
  await loadMonthlySummary();
  await loadTotal();
}

$("expense-form").addEventListener("submit", addExpense);
refreshAll();
