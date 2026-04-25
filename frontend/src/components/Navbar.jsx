import { Link, useLocation } from 'react-router-dom';
import { Camera, History, Car } from 'lucide-react';

export default function Navbar({ stats, cameraStatus }) {
  const location = useLocation();

  return (
    <nav className="navbar">
      <div className="navbar-left">
        <div className="navbar-brand">
          <Car size={24} />
          <span>RADARS</span>
        </div>
      </div>
      <div className="navbar-center">
        <div className="navbar-links">
          <Link to="/" className={location.pathname === '/' ? 'active' : ''}>
            <Camera size={18} />
            <span>Detect</span>
          </Link>
          <Link to="/plates" className={location.pathname === '/plates' ? 'active' : ''}>
            <Car size={18} />
            <span>Plates</span>
          </Link>
          <Link to="/history" className={location.pathname === '/history' ? 'active' : ''}>
            <History size={18} />
            <span>History</span>
          </Link>
        </div>
      </div>
      <div className="navbar-right">
        <div className="navbar-stats">
          <span className="stat-item">
            <span className="stat-label">Reg:</span>
            <span className="stat-value">{stats?.total_vehicles || 0}</span>
          </span>
          <span className="stat-item">
            <span className="stat-label">Total:</span>
            <span className="stat-value">{stats?.total_detections || 0}</span>
          </span>
          <span className="stat-item">
            <span className="stat-label">Today:</span>
            <span className="stat-value">{stats?.today_detections || 0}</span>
          </span>
        </div>
        <div className="status-indicator">
          <span className={`status-dot ${cameraStatus ? 'connected' : 'disconnected'}`}></span>
          <span>{cameraStatus ? 'Ready' : 'Off'}</span>
        </div>
      </div>
    </nav>
  );
}