import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { useEffect } from 'react';
import { useAuthStore } from './store/authStore';
import Login from './pages/Login';
import Register from './pages/Register';
import Deals from './pages/Deals';
import CreateDeal from './pages/CreateDeal';
import DealDetail from './pages/DealDetail';
import ArbitratorDashboard from './pages/ArbitratorDashboard';
import AdminDashboard from './pages/AdminDashboard';

function App() {
  const { loadUser, isAuthenticated } = useAuthStore();

  useEffect(() => {
    loadUser();
  }, [loadUser]);

  return (
    <Router>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route
          path="/deals"
          element={isAuthenticated ? <Deals /> : <Navigate to="/login" />}
        />
        <Route
          path="/deals/create"
          element={isAuthenticated ? <CreateDeal /> : <Navigate to="/login" />}
        />
        <Route
          path="/deals/:id"
          element={isAuthenticated ? <DealDetail /> : <Navigate to="/login" />}
        />
        <Route
          path="/arbitrator"
          element={isAuthenticated ? <ArbitratorDashboard /> : <Navigate to="/login" />}
        />
        <Route
          path="/admin"
          element={isAuthenticated ? <AdminDashboard /> : <Navigate to="/login" />}
        />
        <Route path="/" element={<Navigate to="/deals" />} />
      </Routes>
    </Router>
  );
}

export default App;
