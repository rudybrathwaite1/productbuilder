import { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';

const AuthContext = createContext(null);

const API_URL = process.env.REACT_APP_BACKEND_URL;

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(() => localStorage.getItem('pb_token'));
  const [loading, setLoading] = useState(true);
  const [selectedProduct, setSelectedProduct] = useState(() => {
    const saved = localStorage.getItem('pb_selected_product');
    return saved ? JSON.parse(saved) : null;
  });

  // Set up axios default header
  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    } else {
      delete axios.defaults.headers.common['Authorization'];
    }
  }, [token]);

  // Verify token on mount
  useEffect(() => {
    const verifyToken = async () => {
      if (!token) {
        setLoading(false);
        return;
      }
      try {
        const response = await axios.get(`${API_URL}/api/auth/me`);
        setUser(response.data);
      } catch (error) {
        console.error('Token verification failed:', error);
        logout();
      } finally {
        setLoading(false);
      }
    };
    verifyToken();
  }, [token]);

  const login = async (username, password) => {
    const response = await axios.post(`${API_URL}/api/auth/login`, { username, password });
    const { token: newToken, user: userData } = response.data;
    localStorage.setItem('pb_token', newToken);
    setToken(newToken);
    setUser(userData);
    return userData;
  };

  const logout = () => {
    localStorage.removeItem('pb_token');
    localStorage.removeItem('pb_selected_product');
    setToken(null);
    setUser(null);
    setSelectedProduct(null);
  };

  const selectProduct = (product) => {
    setSelectedProduct(product);
    if (product) {
      localStorage.setItem('pb_selected_product', JSON.stringify(product));
    } else {
      localStorage.removeItem('pb_selected_product');
    }
  };

  const isAdmin = user?.role === 'admin';
  const isProductManager = user?.role === 'product_manager';
  const canManageProduct = isAdmin || isProductManager;

  return (
    <AuthContext.Provider value={{
      user,
      token,
      loading,
      login,
      logout,
      isAdmin,
      isProductManager,
      canManageProduct,
      selectedProduct,
      selectProduct
    }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
