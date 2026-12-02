const loginForm = document.getElementById("login-form");
const registerForm = document.getElementById("register-form");

const emailRule = (value) => {
  if (!value) return "Введите e-mail";
  return isValidEmail(value) ? "" : "E-mail в формате name@example.ru";
};

const loginRules = {
  "login-email": emailRule,
  "login-password": (value) => (value ? "" : "Введите пароль"),
};

const registerRules = {
  "register-name": (value) => (value.length < 2 || value.length > 50 ? "Имя – от 2 до 50 символов" : ""),
  "register-email": emailRule,
  "register-password": (value) => {
    if (value.length < 8) return "Пароль – не короче 8 символов";
    if (!/[A-Za-zА-Яа-яЁё]/.test(value) || !/\d/.test(value)) return "Нужна хотя бы одна буква и одна цифра";
    return "";
  },
  "register-password2": (value) =>
    value === document.getElementById("register-password").value.trim() ? "" : "Пароли не совпадают",
};

async function submitAuth(form, url, body, resultId) {
  const result = document.getElementById(resultId);
  const button = form.querySelector("[type=submit]");
  button.disabled = true;
  showStatus(result, "");
  try {
    await apiRequest(url, { method: "POST", body });
    window.location.href = "profile.html";
  } catch (error) {
    showStatus(result, error.message, "error");
    button.disabled = false;
  }
}

loginForm.addEventListener("submit", (event) => {
  event.preventDefault();
  if (!validateForm(loginRules)) return;
  submitAuth(loginForm, "/api/auth/login", {
    email: document.getElementById("login-email").value.trim(),
    password: document.getElementById("login-password").value,
  }, "login-result");
});

registerForm.addEventListener("submit", (event) => {
  event.preventDefault();
  if (!validateForm(registerRules)) return;
  submitAuth(registerForm, "/api/auth/register", {
    name: document.getElementById("register-name").value.trim(),
    email: document.getElementById("register-email").value.trim(),
    password: document.getElementById("register-password").value,
  }, "register-result");
});

clearErrorsOnInput(loginForm);
clearErrorsOnInput(registerForm);

apiRequest("/api/auth/status").then((status) => {
  if (status.authenticated) {
    showStatusHtml(document.getElementById("auth-status"),
      `Вы уже вошли как ${escapeHtml(status.name)}. <a href="profile.html">Перейти в кабинет</a>`, "ok");
  }
}).catch(() => {});
