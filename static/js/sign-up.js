document.getElementById('sign-up-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  
  const name = document.getElementById('name').value;
  const email = document.getElementById('email').value;
  const password = document.getElementById('password').value;
  const confirmPassword = document.getElementById('confirm-password').value;
  
  if (password !== confirmPassword) {
    alert('Passwords do not match');
    return;
  }
  
  try {
    await AuthService.register({ name, email, password });
    alert('Registration successful! Please login.');
    window.location.href = '/login';
  } catch (error) {
    alert('Registration failed: ' + error.message);
  }
}); 