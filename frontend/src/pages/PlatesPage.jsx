import { useState, useEffect } from 'react';
import { Search, Download, Trash2, RefreshCw, FileSpreadsheet, FileText } from 'lucide-react';
import { getRegisteredPlates, deletePlate, exportExcel, exportPdf } from '../api/client';

export default function PlatesPage() {
  const [plates, setPlates] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const limit = 20;

  const fetchPlates = async () => {
    setLoading(true);
    setError('');
    try {
      const params = { page, limit };
      if (search) params.search = search;
      const data = await getRegisteredPlates(params);
      setPlates(data.items || []);
      setTotal(data.total || 0);
    } catch (err) {
      setError(err.message || 'Failed to load plates');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPlates();
  }, [page, search]);

  const handleDelete = async (id) => {
    if (!confirm('Delete this plate?')) return;
    try {
      await deletePlate(id);
      fetchPlates();
    } catch (err) {
      alert(err.message || 'Delete failed');
    }
  };

  const handleExportExcel = async () => {
    try {
      const blob = await exportExcel({});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `registered_plates_${new Date().toISOString().split('T')[0]}.xlsx`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      alert('Export failed: ' + err.message);
    }
  };

  const handleExportPdf = async () => {
    try {
      const blob = await exportPdf({});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `registered_plates_${new Date().toISOString().split('T')[0]}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      alert('Export failed: ' + err.message);
    }
  };

  const totalPages = Math.ceil(total / limit);

  return (
    <div className="page-container">
      <h1>Registered Plates</h1>

      <div className="toolbar">
        <div className="search-box">
          <Search size={18} />
          <input
            type="text"
            placeholder="Search plate or owner..."
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1); }}
          />
        </div>
        <button className="btn btn-secondary" onClick={fetchPlates} title="Refresh">
          <RefreshCw size={18} />
        </button>
        <div className="export-btns">
          <button className="btn btn-export" onClick={handleExportExcel}>
            <FileSpreadsheet size={18} />
            <span>Excel</span>
          </button>
          <button className="btn btn-export" onClick={handleExportPdf}>
            <FileText size={18} />
            <span>PDF</span>
          </button>
        </div>
      </div>

      {error && <div className="error-message">{error}</div>}

      <div className="table-container" style={{width:'100%',overflow:'auto'}}>
        <table className="data-table" style={{width:'100%'}}>
          <thead>
            <tr>
              <th style={{width:'25%'}}>Plate</th>
              <th style={{width:'30%'}}>Owner</th>
              <th style={{width:'20%'}}>Phone</th>
              <th style={{width:'20%'}}>Registered</th>
              <th style={{width:'5%'}}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan="5" className="loading">Loading...</td></tr>
            ) : plates.length === 0 ? (
              <tr><td colSpan="5" className="empty">No plates found</td></tr>
            ) : (
              plates.map((plate) => (
                <tr key={plate.id}>
                  <td className="plate-cell">{plate.plate_number}</td>
                  <td>{plate.owner_name}</td>
                  <td>{plate.owner_phone || '-'}</td>
                  <td>{new Date(plate.created_at).toLocaleDateString()}</td>
                  <td>
                    <button
                      className="btn btn-icon btn-danger"
                      onClick={() => handleDelete(plate.id)}
                      title="Delete"
                    >
                      <Trash2 size={16} />
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {totalPages > 1 && (
        <div className="pagination">
          <button disabled={page === 1} onClick={() => setPage(1)}>First</button>
          <button disabled={page === 1} onClick={() => setPage(p => p - 1)}>Prev</button>
          <span>Page {page} of {totalPages}</span>
          <button disabled={page === totalPages} onClick={() => setPage(p => p + 1)}>Next</button>
          <button disabled={page === totalPages} onClick={() => setPage(totalPages)}>Last</button>
        </div>
      )}
    </div>
  );
}