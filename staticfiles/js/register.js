document.getElementById("registerForm").addEventListener("submit", function(event) {
  const name = document.getElementById("name").value.trim();
  const username = document.getElementById("username").value.trim();
  const email = document.getElementById("email").value.trim();
  const phone = document.getElementById("phone").value.trim();
  const password = document.getElementById("password").value.trim();
  const errorMsg = document.getElementById("error-msg");

  errorMsg.textContent = ""; // Clear old errors

  // Validate name
  if (name.length < 3) {
    errorMsg.textContent = "Name must be at least 3 characters long.";
    event.preventDefault();
    return;
  }

  // Validate username
  if (username.length < 3) {
    errorMsg.textContent = "Username must be at least 3 characters long.";
    event.preventDefault();
    return;
  }

  // Validate email format
  const emailPattern = /^[^ ]+@[^ ]+\.[a-z]{2,3}$/;
  if (!email.match(emailPattern)) {
    errorMsg.textContent = "Enter a valid email address.";
    event.preventDefault();
    return;
  }

  // Validate phone number
  const phonePattern = /^[0-9]{10}$/;
  if (!phone.match(phonePattern)) {
    errorMsg.textContent = "Phone number must be exactly 10 digits.";
    event.preventDefault();
    return;
  }

  // Validate password
  if (password.length < 6) {
    errorMsg.textContent = "Password must be at least 6 characters long.";

    event.preventDefault();
    return;
  }
  
});
