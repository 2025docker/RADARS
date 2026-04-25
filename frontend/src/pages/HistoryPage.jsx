import { useState, useEffect } from 'react';
import { FileSpreadsheet, FileText } from 'lucide-react';
import { getHistory, exportExcel, exportPdf } from '../api/client';

export default function HistoryPage() {
  const [history, setHistory] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [plateFilter, setPlateFilter] = useState('');
  
  const fetchHistory = async () => {
    try {
      const params = { page, limit: 10 };
      if (startDate) params.start_date = startDate;
      if (endDate) params.end_date = endDate;
      if (plateFilter) params.plate = plateFilter;
      
      const data = await getHistory(params);
      setHistory(data.items || []);
      setTotal(data.total || 0);
    } catch (err) {
      console.error('Error fetching history:', err);
    }
  };
  
  useEffect(() => {
    fetchHistory();
  }, [page, startDate, endDate, plateFilter]);
  
  const handleExportExcel = async () => {
    try {
      const params = {};
      if (startDate) params.start_date = startDate;
      if (endDate) params.end_date = endDate;
      
      const blob = await exportExcel(params);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `detection_history_${new Date().toISOString().split('T')[0]}.xlsx`;
      a.click();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error('Export error:', err);
      alert('Export failed');
    }
  };
  
  const handleExportPdf = async () => {
    try {
      const params = {};
      if (startDate) params.start_date = startDate;
      if (endDate) params.end_date = endDate;
      
      const blob = await exportPdf(params);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `detection_history_${new Date().toISOString().split('T')[0]}.pdf`;
      a.click();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error('Export error:', err);
      alert('Export failed');
    }
  };
  
  const getImageUrl = (path) => {
    if (!path) return null;
    const baseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8080';
    return `${baseUrl}${path}`;
  };
  
  const formatDate = (dateStr) => {
    if (!dateStr) return '-';
    const date = new Date(dateStr);
    const jakartaDate = new Date(date.getTime() + (7 * 60) * 60 * 1000);
    return jakartaDate.toLocaleString('id-ID', { 
      timeZone: 'Asia/Jakarta',
      year: 'numeric', month: 'short', day: 'numeric',
      hour: '2-digit', minute: '2-digit'
    });
  };
  
  const totalPages = Math.ceil(Math.max(total, 1) / 10);
  
  return (
    <div className="page-container" style={{overflowX:'auto'}}>
      <h1>Detection History</h1>
      
      <div className="toolbar">
        <div className="filters">
          <input 
            type="date" 
            value={startDate} 
            onChange={e => setStartDate(e.target.value)}
            placeholder="Start"
          />
          <input 
            type="date" 
            value={endDate} 
            onChange={e => setEndDate(e.target.value)}
            placeholder="End"
          />
          <input 
            type="text" 
            value={plateFilter} 
            onChange={e => setPlateFilter(e.target.value)}
            placeholder="Plate..."
          />
        </div>
        <div className="export-btns">
          <button className="btn btn-export" onClick={handleExportExcel}>
            <FileSpreadsheet size={16} /> Excel
          </button>
          <button className="btn btn-export" onClick={handleExportPdf}>
            <FileText size={16} /> PDF
          </button>
        </div>
      </div>
      
      <div className="table-container">
        <table className="data-table">
          <thead>
            <tr>
              <th style={{width:'40%'}}>Timestamp</th>
              <th style={{width:'25%'}}>Plate</th>
              <th style={{width:'20%'}}>Owner</th>
              <th style={{width:'10%'}}>Face</th>
              <th style={{width:'5%'}}>Conf</th>
            </tr>
          </thead>
          <tbody>
            {history.length === 0 ? (
              <tr>
                <td colSpan="5" className="empty">No records</td>
              </tr>
            ) : (
              history.slice(0, 10).map((item, idx) => (
                <tr key={item.id || idx}>
                  <td>{formatDate(item.timestamp)}</td>
                  <td style={{fontWeight:600}}>{item.plate_number}</td>
                  <td>{item.owner_name || '-'}</td>
                  <td>
                    {item.face_url ? (
                      <img src={getImageUrl(item.face_url)} alt="Face" className="thumbnail" />
                    ) : <span style={{color:'#94A3B8'}}>-</span>}
                  </td>
                  <td>{item.confidence ? (item.confidence*100).toFixed(0)+'%' : '-'}</td>
                </tr>
              ))
)}
          </tbody>
        </table>
        </div>
      
      {total > 10 && (
        <div className="pagination">
          <button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}>Prev</button>
          <span>{page} / {totalPages}</span>
          <button onClick={() => setPage(p => p + 1)} disabled={page >= totalPages}>Next</button>
        </div>
      )}
    </div>
  );
}