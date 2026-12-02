class ApiError extends Error {
  constructor(message, status, data) {
    super(message);
    this.status = status;
    this.data = data;
  }
}

async function apiRequest(url, options = {}) {
  const settings = { method: options.method || "GET", headers: {} };
  if (options.body !== undefined) {
    settings.headers["Content-Type"] = "application/json";
    settings.body = JSON.stringify(options.body);
  }
  let response;
  try {
    response = await fetch(url, settings);
  } catch (error) {
    throw new ApiError("Нет связи с сервером. Проверьте подключение к интернету.", 0);
  }
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    throw new ApiError((data && data.detail) || `Ошибка сервера (${response.status})`, response.status, data);
  }
  return data;
}

async function updateAccountLink() {
  const link = document.getElementById("account-link");
  try {
    const status = await apiRequest("/api/auth/status");
    if (status.authenticated) {
      link.textContent = "Кабинет";
      link.href = "profile.html";
    }
  } catch (error) {
    link.textContent = "Войти";
  }
}

updateAccountLink();
