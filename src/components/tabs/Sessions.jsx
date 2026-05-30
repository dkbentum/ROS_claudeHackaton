import React, { useState, useEffect } from 'react'
import Calendar from '../Calendar'

const Sessions = ({ history, apiUrl }) => {
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0])
  const [filter, setFilter] = useState('All')
  const [daySessions, setDaySessions] = useState([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    let cancelled = false
    
    const fetchSessions = async () => {
      setLoading(true)
      try {
        const res = await fetch(`${apiUrl}/api/sessions?date=${selectedDate}`)
        if (res.ok) {
          const data = await res.json()
          if (!cancelled) setDaySessions(data)
        } else {
          // Fallback to local history
          if (!cancelled) setDaySessions(history.filter(s => s.date === selectedDate))
        }
      } catch (err) {
        if (!cancelled) setDaySessions(history.filter(s => s.date === selectedDate))
      } finally {
        if (!cancelled) setLoading(false)
      }
    }

    fetchSessions()
    return () => { cancelled = true }
  }, [selectedDate, history, apiUrl])

  const formatDate = (iso) => {
    return new Date(iso).toLocaleDateString('en-GB', {
      weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'
    })
  }

  const filtered = filter === 'All' 
    ? daySessions 
    : daySessions.filter(s => s.category === filter)
  
  const sorted = [...filtered].sort((a, b) => a.time.localeCompare(b.time))

  return (
    <div className="sessions-view">
      <div className="sessions-layout">
        <aside>
          <Calendar
            sessions={history}
            selectedDate={selectedDate}
            onSelect={(date) => {
              setSelectedDate(date)
              setFilter('All')
            }}
          />
        </aside>

        <section className="sessions-detail">
          <div className="detail-header">
            <div className="detail-date">{formatDate(selectedDate)}</div>
            <div className="filter-row">
              {['All', 'Client', 'Worker', 'Passer'].map(f => (
                <button
                  key={f}
                  className={`filter-btn ${filter === f ? 'active ' + f.toLowerCase() : ''}`}
                  onClick={() => setFilter(f)}
                >
                  {f} {filter === f && `(${sorted.length})`}
                </button>
              ))}
            </div>
          </div>

          <div className="session-strip">
            {loading ? (
              <p className="empty-state">Loading sessions...</p>
            ) : sorted.length === 0 ? (
              <p className="empty-state">No sessions recorded for this day</p>
            ) : (
              sorted.map((s, idx) => (
                <div
                  key={s.id || `${s.room}-${s.time}-${idx}`}
                  className={`session-box ${s.category.toLowerCase()}`}
                >
                  <span className="sb-room">{s.room}</span>
                  <span className="sb-time">{s.time}</span>
                  <div className="room-tooltip">
                    {s.category} • {s.duration}<br />
                    Room {s.room} at {s.time}
                  </div>
                </div>
              ))
            )}
          </div>
        </section>
      </div>

      <div className="legend" style={{ marginTop: '32px' }}>
        <div className="legend-item"><div className="legend-dot client" /> Client (Guest)</div>
        <div className="legend-item"><div className="legend-dot worker" /> Worker (Staff)</div>
        <div className="legend-item"><div className="legend-dot passer" /> Passer (Brief)</div>
      </div>
    </div>
  )
}

export default Sessions
