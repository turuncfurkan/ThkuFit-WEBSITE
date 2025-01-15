function requireAuth() {
  // Skip auth check if already on login page
  if (window.location.pathname === '/login') {
    return true;
  }

  if (!AuthService.checkAuth()) {
    window.location.href = '/login';
    return false;
  }
  return true;
}

// Add to protected pages
document.addEventListener('DOMContentLoaded', () => {
  requireAuth();
}); 