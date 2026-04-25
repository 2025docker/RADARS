import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { useState, useEffect } from 'react';
import Dashboard from './pages/Dashboard';
import PlatesPage from './pages/PlatesPage';
import HistoryPage from './pages/HistoryPage';
import Navbar from './components/Navbar';
import { getStats, getHistory } from './api/client';

export default function App() {
  const [stats, setStats] = useState({});
  const [cameraStatus, setCameraStatus] = useState(false);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const statsData = await getStats();
        const historyData = await getHistory({ limit: 20 });
        
        const today = new Date().toISOString().split('T')[0];
        
        const records = historyData.items || [];
        const todayCount = records.filter(r => r.timestamp && r.timestamp.startsWith(today)).length;
        
        setStats({
          total_vehicles: statsData.total_vehicles || 0,
          total_detections: statsData.total_detections || 0,
          today_detections: todayCount
        });
      } catch (err) {
        setStats({ total_vehicles: 0, total_detections: 0, today_detections: 0 });
      }
    };
    
    fetchStats();
  }, []);

  return (
    <Router>
      <div className="app">
        <Navbar stats={stats} cameraStatus={cameraStatus} />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard setCameraStatus={setCameraStatus} />} />
            <Route path="/history" element={<HistoryPage />} />
            <Route path="/plates" element={<PlatesPage />} />
          </Routes>
        </main>
        <footer className="app-footer">
          Create by AI Border Squadteam @ 2026
        </footer>
      </div>
    </Router>
  );
}