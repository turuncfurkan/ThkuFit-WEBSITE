function updateAuthButton() {
  const authButton = document.getElementById('auth-button');
  const authLink = document.getElementById('auth-link');
  
  if (AuthService.checkAuth()) {
    authLink.href = '#';
    authLink.textContent = 'Logout';
    authLink.onclick = (e) => {
      e.preventDefault();
      AuthService.logout();
    };
  } else {
    authLink.href = 'login';
    authLink.textContent = 'Sign In';
  }
}

document.addEventListener('DOMContentLoaded', updateAuthButton); 