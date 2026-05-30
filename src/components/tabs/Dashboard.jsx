import React from 'react'
import RoomGrid from '../RoomGrid'

const Dashboard = ({ rooms, lastUpdated }) => {
  const occupiedCount = rooms.filter(r => r.occupied).length
  const availableCount = rooms.length - occupiedCount
  const clientCount = rooms.filter(r => r.category === 'Client').length
  const workerCount = rooms.filter(r => r.category === 'Worker').length

  return (
    <div className="dashboard-tab">
      <div className="stats-row">
        <div className="stat-box">
          <div className="stat-label">Occupied</div>
          <div className="stat-value green">{occupiedCount}</div>
        </div>
        <div className="stat-box">
          <div className="stat-label">Available</div>
          <div className="stat-value">{availableCount}</div>
        </div>
        <div className="stat-box">
          <div className="stat-label">Clients</div>
          <div className="stat-value green">{clientCount}</div>
        </div>
        <div className="stat-box">
          <div className="stat-label">Staff</div>
          <div className="stat-value">{workerCount}</div>
        </div>
      </div>

      <RoomGrid rooms={rooms} />

      {lastUpdated && (
        <div className="app-subtitle" style={{ marginTop: '32px', textAlign: 'right' }}>
          Last polled: {lastUpdated}
        </div>
      )}
    </div>
  )
}

export default Dashboard
