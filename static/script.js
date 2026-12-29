const form = document.querySelector("#user-form-element");
const rows = document.querySelector("#user-rows");
const emptyState = document.querySelector("#empty-state");
const userCount = document.querySelector("#user-count");
const notice = document.querySelector("#notice");
const passwordInput = document.querySelector("#password");
const passwordHint = document.querySelector("#password-hint");
const submitButton = document.querySelector("#submit-button");
const cancelButton = document.querySelector("#cancel-edit");
const formTitle = document.querySelector("#form-title");
let noticeTimer;

function showNotice(message, isError = false) {
  window.clearTimeout(noticeTimer);
  notice.textContent = message;
  notice.classList.toggle("error", isError);
  notice.hidden = false;
  noticeTimer = window.setTimeout(() => {
    notice.hidden = true;
  }, 5000);
}

async function request(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  if (!response.ok) {
    let message = `Request failed (${response.status}).`;
    try {
      const body = await response.json();
      message = body.detail || message;
    } catch {
      // Keep the HTTP status message when the server does not return JSON.
    }
    throw new Error(message);
  }

  return response.status === 204 ? null : response.json();
}

function addCell(row, text, className = "") {
  const cell = document.createElement("td");
  cell.textContent = text;
  if (className) {
    cell.className = className;
  }
  row.append(cell);
  return cell;
}

function makeAction(label, className, handler) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = `row-button ${className}`.trim();
  button.textContent = label;
  button.addEventListener("click", handler);
  return button;
}

function renderUsers(users) {
  rows.replaceChildren();
  userCount.textContent = String(users.length);
  emptyState.hidden = users.length > 0;

  for (const user of users) {
    const row = document.createElement("tr");
    addCell(row, `${user.firstname} ${user.lastname}`, "user-name");
    addCell(row, user.emailid, "user-email");
    const actions = addCell(row, "", "actions");
    actions.append(
      makeAction("Edit", "", () => beginEdit(user)),
      makeAction("Delete", "delete", () => removeUser(user)),
    );
    rows.append(row);
  }
}

async function loadUsers() {
  try {
    renderUsers(await request("/api/users"));
  } catch (error) {
    showNotice(error.message, true);
  }
}

function beginEdit(user) {
  document.querySelector("#user-id").value = String(user.id);
  document.querySelector("#firstname").value = user.firstname;
  document.querySelector("#lastname").value = user.lastname;
  document.querySelector("#emailid").value = user.emailid;
  passwordInput.value = "";
  passwordInput.required = false;
  passwordInput.placeholder = "Leave blank to keep current";
  passwordHint.textContent = "Leave blank to keep the current password.";
  submitButton.firstChild.textContent = "Save changes ";
  formTitle.textContent = "Edit user";
  cancelButton.hidden = false;
  document.querySelector("#user-form").scrollIntoView({ behavior: "smooth" });
}

function resetForm() {
  form.reset();
  document.querySelector("#user-id").value = "";
  passwordInput.required = true;
  passwordInput.placeholder = "";
  passwordHint.textContent = "At least 8 characters.";
  submitButton.firstChild.textContent = "Add user ";
  formTitle.textContent = "Add a user";
  cancelButton.hidden = true;
}

async function removeUser(user) {
  if (!window.confirm(`Delete ${user.firstname} ${user.lastname}?`)) {
    return;
  }
  try {
    await request(`/api/users/${user.id}`, { method: "DELETE" });
    showNotice("User deleted.");
    await loadUsers();
  } catch (error) {
    showNotice(error.message, true);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const userId = document.querySelector("#user-id").value;
  const password = passwordInput.value;
  const user = {
    firstname: document.querySelector("#firstname").value.trim(),
    lastname: document.querySelector("#lastname").value.trim(),
    emailid: document.querySelector("#emailid").value.trim(),
  };
  if (password) {
    user.password = password;
  }

  try {
    await request(userId ? `/api/users/${userId}` : "/api/users", {
      method: userId ? "PUT" : "POST",
      body: JSON.stringify(user),
    });
    showNotice(userId ? "User updated." : "User created.");
    resetForm();
    await loadUsers();
  } catch (error) {
    showNotice(error.message, true);
  }
});

cancelButton.addEventListener("click", resetForm);
document.querySelector("#refresh-button").addEventListener("click", loadUsers);
loadUsers();
