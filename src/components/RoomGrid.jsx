import React from 'react'
import RoomCard from './RoomCard'

const RoomGrid = ({ rooms }) => {
  const legendItems = [
    { cls: 'empty',  label: 'Vacant' },
    { cls: 'client', label: 'Client' },
    { cls: 'worker', label: 'Worker' },
    { cls: 'passer', label: 'Passer' }
  ]

  return (
    <section className="room-grid-section">
      <div className="section-title">Rooms</div>
      <div className="room-grid">
        {rooms.map(room => (
          <RoomCard key={room.id} room={room} />
        ))}
      </div>
      <div className="legend">
        {legendItems.map(item => (
          <div key={item.label} className="legend-item">
            <div className={`legend-dot ${item.cls}`} />
            <span>{item.label}</span>
          </div>
        ))}
      </div>
    </section>
  )
}

export default RoomGrid
