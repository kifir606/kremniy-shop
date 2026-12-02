function showFieldError(input, message) {
  const errorElement = document.getElementById(`${input.id}-error`);
  if (message) {
    input.setAttribute("aria-invalid", "true");
    input.setAttribute("aria-describedby", errorElement.id);
  } else {
    input.removeAttribute("aria-invalid");
    input.removeAttribute("aria-describedby");
  }
  errorElement.textContent = message;
}

function isValidEmail(value) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(value);
}

function validateForm(rules) {
  let firstInvalid = null;
  for (const [fieldId, check] of Object.entries(rules)) {
    const input = document.getElementById(fieldId);
    const value = input.type === "checkbox" ? input.checked : input.value.trim();
    const message = check(value);
    showFieldError(input, message);
    if (message && !firstInvalid) firstInvalid = input;
  }
  if (firstInvalid) firstInvalid.focus();
  return firstInvalid === null;
}

function clearErrorsOnInput(form) {
  form.addEventListener("input", (event) => {
    if (event.target.getAttribute("aria-invalid") === "true") {
      showFieldError(event.target, "");
    }
  });
}
