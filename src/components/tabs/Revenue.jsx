import React from 'react'

const Revenue = ({ history, roomRates }) => {
  const today = new Date().toISOString().split('T')[0]
  
  const clientSessionsToday = history.filter(s => s.date === today && s.category === 'Client')
  
  const countByRoom = clientSessionsToday.reduce((acc, s) => {
    acc[s.room] = (acc[s.room] || 0) + 1
    return acc
  }, {})

  const rows = Object.keys(roomRates).sort().map(roomId => {
    const rate = roomRates[roomId] || 0
    const sessions = countByRoom[roomId] || 0
    const revenue = rate * sessions
    return { roomId, rate, sessions, revenue }
  })

  const totalRevenue = rows.reduce((sum, r) => sum + r.revenue, 0)
  const maxRevenue = Math.max(...rows.map(r => r.revenue), 1)

  return (
    <div className="revenue-view">
      <div className="revenue-banner">
        <div>
          <div className="banner-label">Today's Revenue</div>
          <div className="banner-value">GHS {totalRevenue.toFixed(2)}</div>
        </div>
        <div style={{ textAlign: 'right' }}>
          <div className="banner-label">Client Sessions</div>
          <div className="banner-value">{clientSessionsToday.length}</div>
        </div>
      </div>

      <div className="revenue-table-wrap">
        <div className="rev-header">
          <div>Room</div>
          <div>Rate / stay</div>
          <div>Sessions</div>
          <div>Revenue</div>
          <div></div>
        </div>
        {rows.map(row => (
          <div key={row.roomId} className="rev-row">
            <div className="room-number">{row.roomId}</div>
            <div style={{ color: '#8b949e' }}>GHS {row.rate}</div>
            <div>{row.sessions || '--'}</div>
            <div className={row.sessions > 0 ? 'rev-amount' : ''}>
              {row.sessions > 0 ? `GHS ${row.revenue.toFixed(2)}` : '--'}
            </div>
            <div className="rev-bar-wrap">
              <div
                className="rev-bar"
                style={{ width: `${(row.revenue / maxRevenue) * 100}%` }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default Revenue
