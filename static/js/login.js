document.getElementById('login-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  
  const email = document.getElementById('email').value;
  const password = document.getElementById('password').value;
  
  try {
    const success = await AuthService.login(email, password);
    if (success) {
      window.location.href = '/user';
    } else {
      alert('Login failed. Please check your credentials.');
    }
  } catch (error) {
    alert('Login failed: ' + error.message);
  }
}); 