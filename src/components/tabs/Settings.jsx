import React, { useState } from 'react'

const Settings = ({ roomRates, onRatesChange }) => {
  const [rates, setRates] = useState({ ...roomRates })
  const [saved, setSaved] = useState(false)

  const handleSave = () => {
    onRatesChange(rates)
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  const handleChange = (roomId, val) => {
    const num = parseFloat(val) || 0
    setRates(prev => ({ ...prev, [roomId]: num }))
    setSaved(false)
  }

  return (
    <div className="settings-view">
      <section className="settings-section">
        <div className="section-title">Room Rates (GHS)</div>
        <div className="rates-grid">
          {Object.keys(rates).sort().map(roomId => (
            <div key={roomId} className="rate-row">
              <label>Room {roomId}</label>
              <div className="rate-input-wrap">
                <span className="currency">GHS</span>
                <input
                  type="number"
                  min="0"
                  value={rates[roomId]}
                  onChange={(e) => handleChange(roomId, e.target.value)}
                />
              </div>
            </div>
          ))}
        </div>
        <button
          className={`save-btn ${saved ? 'saved' : ''}`}
          onClick={handleSave}
        >
          {saved ? 'Saved!' : 'Save Rates'}
        </button>
      </section>

      <section className="settings-section">
        <div className="section-title">System Connection</div>
        <div className="config-display">
          <div className="config-row">
            <span>MQTT Broker</span>
            <code>localhost : 1883</code>
          </div>
          <div className="config-row">
            <span>MQTT Topic</span>
            <code>hotel/rooms/+/status</code>
          </div>
          <div className="config-row">
            <span>HTTP API</span>
            <code>http://localhost:8000</code>
          </div>
          <div className="config-row">
            <span>Poll Interval</span>
            <code>5 s</code>
          </div>
          <div className="config-row">
            <span>Claude Model</span>
            <code>claude-haiku-4-5-20251001</code>
          </div>
        </div>
        <div className="app-subtitle" style={{ marginTop: '12px' }}>
          Configured in <code>backend/config.py</code>
        </div>
      </section>
    </div>
  )
}

export default Settings
