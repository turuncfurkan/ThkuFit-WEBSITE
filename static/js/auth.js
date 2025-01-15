const AuthService = {
  isAuthenticated: false,
  token: null,
  user: null,

  login: async (email, password) => {
    try {
      const response = await fetch('/api/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
      });

      if (response.ok) {
        const data = await response.json();
        AuthService.token = data.token;
        AuthService.user = data.user;
        AuthService.isAuthenticated = true;
        localStorage.setItem('token', data.token);
        localStorage.setItem('user', JSON.stringify(data.user));
        return true;
      }
      return false;
    } catch (error) {
      console.error('Login error:', error);
      return false;
    }
  },

  register: async (userData) => {
    try {
      const response = await fetch('/api/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(userData),
      });

      if (response.ok) {
        return true;
      }
      const error = await response.json();
      throw new Error(error.message || 'Registration failed');
    } catch (error) {
      console.error('Registration error:', error);
      throw error;
    }
  },

  logout: () => {
    AuthService.token = null;
    AuthService.user = null;
    AuthService.isAuthenticated = false;
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = '/login';
  },

  checkAuth: () => {
    const token = localStorage.getItem('token');
    const user = localStorage.getItem('user');
    if (token && user) {
      AuthService.token = token;
      AuthService.user = JSON.parse(user);
      AuthService.isAuthenticated = true;
      console.log(AuthService);
      return true;
    }
    return false;
  }
}; 