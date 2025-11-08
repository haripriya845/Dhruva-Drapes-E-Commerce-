document.addEventListener("DOMContentLoaded", function () {
  const form = document.getElementById("registerForm");
  const errorMsg = document.getElementById("error-msg");

  if (!form) return; // Stop if form not found

  form.addEventListener("submit", function (event) {
    const name = document.getElementById("name").value.trim();
    const username = document.getElementById("username").value.trim();
    const email = document.getElementById("email").value.trim();
    const phone = document.getElementById("phone").value.trim();
    const password = document.getElementById("password").value.trim();

    errorMsg.textContent = ""; // Clear old errors
    errorMsg.style.color = "#dc2626";

    const showError = (msg, fieldId) => {
      errorMsg.innerHTML = msg;
      const field = document.getElementById(fieldId);
      field.classList.add("input-error");
      field.focus();
      event.preventDefault();
    };

    document.querySelectorAll("input").forEach(el => el.classList.remove("input-error"));

    if (name.length < 3)
      return showError("Name must be at least 3 characters long.", "name");

    if (username.length < 3)
      return showError("Username must be at least 3 characters long.", "username");

    const emailPattern = /^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i;
    if (!email.match(emailPattern))
      return showError("Enter a valid email address.", "email");

    const phonePattern = /^[0-9]{10}$/;
    if (!phone.match(phonePattern))
      return showError("Phone number must be exactly 10 digits.", "phone");

    const strongPassword =
      /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$/;

    if (!password.match(strongPassword)) {
      errorMsg.innerHTML = `
        Password must be at least <strong>8 characters</strong> long and include:
        <ul>
          <li>At least one uppercase letter</li>
          <li>At least one lowercase letter</li>
          <li>At least one number</li>
          <li>At least one special character (@, #, $, %, etc.)</li>
        </ul>`;
      document.getElementById("password").classList.add("input-error");
      document.getElementById("password").focus();
      event.preventDefault();
    }
  });
});
