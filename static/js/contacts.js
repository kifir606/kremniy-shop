const feedbackForm = document.getElementById("feedback-form");
const feedbackResult = document.getElementById("feedback-result");

const feedbackRules = {
  "feedback-name": (value) => (value.length < 2 || value.length > 50 ? "Имя – от 2 до 50 символов" : ""),
  "feedback-email": (value) => {
    if (!value) return "Укажите e-mail";
    return isValidEmail(value) ? "" : "E-mail в формате name@example.ru";
  },
  "feedback-topic": (value) => (value ? "" : "Выберите тему"),
  "feedback-message": (value) => (value.length < 10 ? "Сообщение – не короче 10 символов" : ""),
  "feedback-consent": (checked) => (checked ? "" : "Нужно согласие на обработку данных"),
};

feedbackForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  showStatus(feedbackResult, "");
  if (!validateForm(feedbackRules)) return;
  const button = feedbackForm.querySelector("[type=submit]");
  button.disabled = true;
  const name = document.getElementById("feedback-name").value.trim();
  try {
    await apiRequest("/api/feedback", {
      method: "POST",
      body: {
        name,
        email: document.getElementById("feedback-email").value.trim(),
        topic: document.getElementById("feedback-topic").value,
        message: document.getElementById("feedback-message").value.trim(),
      },
    });
    showStatus(feedbackResult, `Спасибо, ${name}! Сообщение отправлено, ответим в течение рабочего дня.`, "ok");
    feedbackForm.reset();
  } catch (error) {
    showStatus(feedbackResult, error.message, "error");
  } finally {
    button.disabled = false;
  }
});

clearErrorsOnInput(feedbackForm);
feedbackForm.addEventListener("change", (event) => {
  if (event.target.type === "checkbox" || event.target.tagName === "SELECT") showFieldError(event.target, "");
});
