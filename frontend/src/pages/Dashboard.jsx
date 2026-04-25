import { useState, useEffect, useRef } from 'react';
import { Camera, User } from 'lucide-react';
import { detectPlate, registerOwner, getStats, updateDetection } from '../api/client';

function RegistrationModal({ isOpen, onClose, plateNumber, onRegister, onPlateChecked }) {
  const [ownerName, setOwnerName] = useState('');
  const [faceImage, setFaceImage] = useState(null);
  const [isCapturing, setIsCapturing] = useState(false);
  const [loading, setLoading] = useState(false);
  const [cameraError, setCameraError] = useState('');
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const [videoReady, setVideoReady] = useState(false);
  const [editPlate, setEditPlate] = useState(plateNumber);
  const [editing, setEditing] = useState(false);
  const [checking, setChecking] = useState(false);
  
  useEffect(() => {
    if (isOpen) {
      setOwnerName('');
      setFaceImage(null);
      setCameraError('');
      setVideoReady(false);
      setEditPlate(plateNumber);
      setEditing(false);
      setChecking(false);
    }
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop());
        streamRef.current = null;
      }
    };
  }, [isOpen, plateNumber]);
  
  useEffect(() => {
    if (isCapturing && videoRef.current && streamRef.current) {
      videoRef.current.srcObject = streamRef.current;
      videoRef.current.onloadedmetadata = () => {
        videoRef.current.play();
        setVideoReady(true);
      };
      videoRef.current.onerror = () => {
        setCameraError('Error loading video stream');
      };
    }
  }, [isCapturing]);
  
  const startCamera = async () => {
    try {
      setCameraError('');
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { facingMode: 'user', width: { ideal: 640 }, height: { ideal: 480 } } 
      });
      streamRef.current = stream;
      setIsCapturing(true);
    } catch (err) {
      console.error('Error accessing camera:', err);
      setCameraError('Could not access camera. Please allow camera permission.');
    }
  };
  
  const captureFace = () => {
    if (videoRef.current && videoReady) {
      const canvas = document.createElement('canvas');
      canvas.width = videoRef.current.videoWidth || 640;
      canvas.height = videoRef.current.videoHeight || 480;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(videoRef.current, 0, 0);
      const image = canvas.toDataURL('image/jpeg', 1.0);
      setFaceImage(image);
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop());
        streamRef.current = null;
      }
      setIsCapturing(false);
      setVideoReady(false);
    }
  };
  
  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
      streamRef.current = null;
    }
    setIsCapturing(false);
    setVideoReady(false);
  };
  
  const checkPlateInDb = async (plate) => {
    try {
      const response = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8080'}/api/detect/check/${encodeURIComponent(plate)}`);
      const result = await response.json();
      return result;
    } catch (err) {
      console.error('Check error:', err);
      return { registered: false, owner: null };
    }
  };
  
  const handleSubmit = async () => {
    const finalPlate = editing ? editPlate : plateNumber;
    if (!finalPlate?.trim()) {
      alert('Please enter plate number');
      return;
    }
    if (!ownerName.trim()) {
      alert('Please enter owner name');
      return;
    }
    if (!faceImage) {
      alert('Please capture owner face');
      return;
    }
    
    setLoading(true);
    try {
      await onRegister({ plate_number: finalPlate.trim().toUpperCase(), owner_name: ownerName, face_image: faceImage });
      onClose();
    } catch (err) {
      alert(err.response?.data?.detail || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };
  
  if (!isOpen) return null;
  
  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Register New Vehicle</h2>
          <button className="modal-close" onClick={onClose}>&times;</button>
        </div>
        <div className="modal-body">
          <div className="form-group">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
              <label style={{ marginBottom: 0 }}>Plate Number</label>
              <button 
                type="button"
                onClick={() => setEditing(!editing)}
                style={{
                  padding: '2px 8px',
                  fontSize: '0.7rem',
                  background: editing ? 'var(--accent)' : '#64748B',
                  color: 'white',
                  border: 'none',
                  borderRadius: '4px',
                  cursor: 'pointer'
                }}
              >
                {editing ? 'Cancel' : 'Edit'}
              </button>
            </div>
            {editing ? (
              <div>
                <input
                  type="text"
                  value={editPlate}
                  onChange={(e) => setEditPlate(e.target.value.toUpperCase())}
                  placeholder="e.g. B 3019 CQD"
                  style={{
                    width: '100%',
                    padding: '10px',
                    fontSize: '1rem',
                    border: '2px solid var(--accent)',
                    borderRadius: '6px'
                  }}
                />
                <div style={{ display: 'flex', gap: '8px', marginTop: '8px' }}>
                  <button 
                    type="button"
                    onClick={async () => {
                      if (!editPlate.trim()) return;
                      setChecking(true);
                      const result = await checkPlateInDb(editPlate.trim().toUpperCase());
                      setChecking(false);
                      
                      if (result.registered) {
                        if (onPlateChecked) {
                          onPlateChecked({
                            detected: true,
                            plate: editPlate.trim().toUpperCase(),
                            confidence: 1.0,
                            registered: true,
                            owner: result.owner
                          });
                        }
                        onClose();
                      } else {
                        setEditing(false);
                      }
                    }}
                    disabled={checking || !editPlate.trim()}
                    style={{
                      flex: 1,
                      padding: '8px',
                      background: 'var(--success)',
                      color: 'white',
                      border: 'none',
                      borderRadius: '6px',
                      cursor: 'pointer'
                    }}
                  >
                    {checking ? 'Checking...' : 'Check & Register'}
                  </button>
                </div>
              </div>
            ) : (
              <input type="text" value={editPlate || ''} disabled style={{ width: '100%' }} />
            )}
          </div>
          <div className="form-group">
            <label>Owner Name</label>
            <input 
              type="text" 
              value={ownerName} 
              onChange={e => setOwnerName(e.target.value)} 
              placeholder="Enter owner name"
            />
          </div>
          <div className="form-group">
            <label>Owner Face</label>
            <div className="face-capture">
              {cameraError && (
                <div style={{ color: '#EF4444', padding: '10px', textAlign: 'center' }}>
                  {cameraError}
                </div>
              )}
              {faceImage ? (
                <div className="face-preview">
                  <img src={faceImage} alt="Captured face" />
                </div>
              ) : isCapturing ? (
                <div className="face-preview">
                  <video 
                    ref={videoRef} 
                    autoPlay 
                    playsInline 
                    muted
                    style={{ width: '100%', height: '100%', objectFit: 'cover' }} 
                  />
                  {!videoReady && (
                    <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#1E293B' }}>
                      <span style={{ color: 'white' }}>Loading camera...</span>
                    </div>
                  )}
                </div>
              ) : (
                <div className="face-preview" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <User size={48} color="#94A3B8" />
                </div>
              )}
              {isCapturing ? (
                <>
                  <button className="capture-face-btn" onClick={captureFace} disabled={!videoReady}>
                    {videoReady ? 'Capture' : 'Wait...'}
                  </button>
                  <button className="capture-face-btn" onClick={stopCamera} style={{ background: '#64748B' }}>Cancel</button>
                </>
              ) : (
                <button className="capture-face-btn" onClick={startCamera}>Open Camera</button>
              )}
            </div>
          </div>
        </div>
        <div className="modal-footer">
          <button className="btn btn-secondary" onClick={onClose}>Cancel</button>
          <button className="btn btn-primary" onClick={handleSubmit} disabled={loading}>
            {loading ? 'Registering...' : 'Register'}
          </button>
        </div>
      </div>
    </div>
  );
}

function InfoModal({ isOpen, onClose, data, onPlateEdited }) {
  const [editing, setEditing] = useState(false);
  const [editPlate, setEditPlate] = useState('');
  const [loading, setLoading] = useState(false);
  
  useEffect(() => {
    if (data?.plate) {
      setEditPlate(data.plate);
    }
  }, [data?.plate]);
  
  const getImageUrl = (path) => {
    if (!path) return null;
    if (path.startsWith('http')) return path;
    const baseUrl = import.meta.env.VITE_API_URL || 'http://localhost:8080';
    return `${baseUrl}${path}`;
  };
  
  const handleSaveEdit = async () => {
    const newPlate = editPlate.trim().toUpperCase();
    if (!newPlate) return;
    
    setLoading(true);
    try {
      const checkResponse = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8080'}/api/detect/check/${encodeURIComponent(newPlate)}`);
      const result = await checkResponse.json();
      
      const editedRecord = {
        ...data,
        id: data.id || Date.now(),
        plate: newPlate,
        plate_number: newPlate,
        registered: result.registered || false,
        owner_name: result.owner?.name || null,
        owner: result.owner || null,
        confidence: 1,
        is_manual: true,
        timestamp: new Date().toISOString()
      };
      
      if (onPlateEdited) {
        onPlateEdited(editedRecord);
      }
      
      setEditing(false);
      onClose();
    } catch (err) {
      console.error('Edit error:', err);
      alert('Failed to check plate');
    } finally {
      setLoading(false);
    }
  };
  
  if (!isOpen || !data) return null;
  
  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Vehicle Information</h2>
          <button className="modal-close" onClick={onClose}>&times;</button>
        </div>
        <div className="modal-body">
          <div className="info-modal-content">
            {editing ? (
              <div className="plate-edit-form">
                <input
                  type="text"
                  value={editPlate}
                  onChange={(e) => setEditPlate(e.target.value.toUpperCase())}
                  placeholder="Enter plate number"
                  autoFocus
                  style={{
                    width: '100%',
                    padding: '12px',
                    fontSize: '1.5rem',
                    textAlign: 'center',
                    fontWeight: 'bold',
                    border: '2px solid var(--accent)',
                    borderRadius: '8px'
                  }}
                />
                <p style={{ fontSize: '0.75rem', color: '#64748B', marginTop: '8px' }}>
                  Will re-check database
                </p>
                <div style={{ display: 'flex', gap: '8px', marginTop: '12px', justifyContent: 'center' }}>
                  <button 
                    className="btn btn-primary" 
                    onClick={handleSaveEdit}
                    disabled={loading || !editPlate.trim()}
                  >
                    {loading ? 'Checking...' : 'Check & Save'}
                  </button>
                  <button 
                    className="btn btn-secondary" 
                    onClick={() => { setEditing(false); setEditPlate(data.plate || ''); }}
                  >
                    Cancel
                  </button>
                </div>
              </div>
            ) : (
              <>
                <div className="plate-display">{data.plate}</div>
                <button 
                  onClick={() => setEditing(true)}
                  style={{
                    padding: '4px 12px',
                    fontSize: '0.75rem',
                    color: '#94A3B8',
                    background: 'transparent',
                    border: '1px solid #475569',
                    borderRadius: '4px',
                    cursor: 'pointer',
                    marginTop: '4px'
                  }}
                >
                  Edit
                </button>
              </>
            )}
            
            <div className="info-owner">
              <h4>Owner Name</h4>
              <p>{data.owner?.name || 'Unknown'}</p>
            </div>
            {data.owner?.face_url ? (
              <div className="info-face">
                <img 
                  src={getImageUrl(data.owner.face_url)} 
                  alt="Owner face"
                  onError={(e) => { e.target.style.display = 'none'; }}
                />
              </div>
            ) : (
              <p style={{ fontSize: '0.8rem', color: '#94A3B8' }}>No face image</p>
            )}
            <div className="info-time">
              Confidence: {((data.confidence || 0) * 100).toFixed(1)}%
            </div>
          </div>
        </div>
        <div className="modal-footer">
          <button className="btn btn-primary" onClick={onClose}>Close</button>
        </div>
      </div>
    </div>
  );
}

export default function Dashboard({ setCameraStatus }) {
  const videoRef = useRef(null);
  const [cameraActive, setCameraActive] = useState(false);
  const [detecting, setDetecting] = useState(false);
  const [result, setResult] = useState(null);
  const [showRegistration, setShowRegistration] = useState(false);
  const [showInfo, setShowInfo] = useState(false);
  const [editingPlate, setEditingPlate] = useState(false);
  const [manualPlate, setManualPlate] = useState('');
  const streamRef = useRef(null);
  
  useEffect(() => {
    if (setCameraStatus) {
      setCameraStatus(cameraActive);
    }
  }, [cameraActive, setCameraStatus]);
  
  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { facingMode: 'environment', width: 1280, height: 720 } 
      });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
      setCameraActive(true);
    } catch (err) {
      console.error('Error accessing camera:', err);
      alert('Could not access camera. Please ensure camera permissions are granted.');
    }
  };
  
  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
      streamRef.current = null;
    }
    setCameraActive(false);
  };
  
  useEffect(() => {
    startCamera();
    return () => stopCamera();
  }, []);
  
  const captureAndDetect = async () => {
    if (!videoRef.current) return;
    
    setDetecting(true);
    setResult(null);
    
    try {
      const canvas = document.createElement('canvas');
      canvas.width = videoRef.current.videoWidth || 1280;
      canvas.height = videoRef.current.videoHeight || 720;
      const ctx = canvas.getContext('2d');
      
      ctx.drawImage(videoRef.current, 0, 0);
      const image = canvas.toDataURL('image/jpeg', 1.0);
      
      const data = await detectPlate(image);
      setResult(data);
      setManualPlate(data.plate || '');
      
      if (data.detected && !data.registered) {
        setShowRegistration(true);
      } else if (data.detected && data.registered) {
        setShowInfo(true);
      }
    } catch (err) {
      console.error('Detection error:', err);
      alert('Detection failed: ' + (err.message || err));
    } finally {
      setDetecting(false);
    }
  };

  const handleManualPlate = (e) => {
    e.preventDefault();
    if (!manualPlate.trim()) return;
    
    const plate = manualPlate.trim().toUpperCase();
    setEditingPlate(false);
    setResult({
      detected: true,
      plate: plate,
      confidence: 0.5,
      registered: false,
      owner: null,
      isManual: true
    });
  };
  
  const handleRegister = async (registerData) => {
    await registerOwner(registerData);
    alert('Vehicle registered successfully!');
    setShowRegistration(false);
    setResult(null);
  };
  
  return (
    <div className="dashboard-content">
      <div className="detection-container">
        <div className="camera-panel">
          <div className="camera-preview">
            {cameraActive ? (
              <video ref={videoRef} autoPlay playsInline />
            ) : (
              <div className="placeholder">
                <Camera size={48} />
                <span>Camera not available</span>
              </div>
            )}
          </div>
          <button 
            className="capture-btn" 
            onClick={captureAndDetect}
            disabled={!cameraActive || detecting}
            style={{ width: 'auto', minWidth: '160px', alignSelf: 'center', marginTop: 'var(--space-md)' }}
          >
            {detecting ? 'Detecting...' : 'Capture & Detect'}
          </button>
        </div>
        
        <div className="result-panel">
          {result ? (
            <div className={`result-card ${result.registered ? 'registered' : 'unknown'}`}>
              {result.detected ? (
                <>
                  <div className="plate-display">{result.plate}</div>
                  {editingPlate ? (
                    <form onSubmit={handleManualPlate} style={{ marginTop: '0.5rem' }}>
                      <input
                        type="text"
                        value={manualPlate}
                        onChange={(e) => setManualPlate(e.target.value.toUpperCase())}
                        placeholder="e.g. B 3019 CQD"
                        autoFocus
                        style={{
                          width: '100%',
                          padding: '8px',
                          fontSize: '1rem',
                          border: '2px solid #3B82F6',
                          borderRadius: '6px',
                          textTransform: 'uppercase'
                        }}
                      />
                      <div style={{ display: 'flex', gap: '8px', marginTop: '8px' }}>
                        <button type="submit" className="btn btn-primary" style={{ flex: 1 }}>
                          Confirm
                        </button>
                        <button 
                          type="button" 
                          className="btn btn-secondary" 
                          style={{ flex: 1 }}
                          onClick={() => setEditingPlate(false)}
                        >
                          Cancel
                        </button>
                      </div>
                    </form>
                  ) : (
                    <button
                      onClick={() => setEditingPlate(true)}
                      style={{
                        marginTop: '8px',
                        padding: '4px 12px',
                        fontSize: '0.75rem',
                        color: '#94A3B8',
                        background: 'transparent',
                        border: '1px solid #475569',
                        borderRadius: '4px',
                        cursor: 'pointer'
                      }}
                    >
                      Edit
                    </button>
                  )}
                  {result.registered ? (
                    <div className="owner-info">
                      <p>Registered Vehicle</p>
                      {result.owner && (
                        <>
                          <h4>Owner: {result.owner.name}</h4>
                          {result.owner.face_url && (
                            <img 
                              src={result.owner.face_url.startsWith('http') ? result.owner.face_url : `${import.meta.env.VITE_API_URL || 'http://localhost:8080'}${result.owner.face_url}`}
                              alt="Owner" 
                              style={{ width: 100, height: 100, borderRadius: 8, objectFit: 'cover', marginTop: 8 }}
                            />
                          )}
                        </>
                      )}
                    </div>
                  ) : (
                    <p style={{ color: '#F59E0B', marginTop: '1rem' }}>Unregistered - Click to register</p>
                  )}
                </>
              ) : (
                <p>No license plate detected</p>
              )}
            </div>
          ) : (
            <div className="result-card">
              <p style={{ color: '#64748B' }}>Capture an image to detect license plate</p>
            </div>
          )}
        </div>
      </div>
      
      <RegistrationModal 
        isOpen={showRegistration}
        onClose={() => setShowRegistration(false)}
        plateNumber={manualPlate || result?.plate || ''}
        onRegister={handleRegister}
        onPlateChecked={(data) => {
          setResult(data);
          setShowRegistration(false);
          if (data.registered) {
            setShowInfo(true);
          }
        }}
      />
      
      <InfoModal 
        isOpen={showInfo}
        onClose={() => setShowInfo(false)}
        data={result}
        onPlateEdited={(updated) => setResult(updated)}
      />
    </div>
  );
}