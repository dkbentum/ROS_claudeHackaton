import React from 'react'

const RoomCard = ({ room }) => {
  const { id, occupied, category, since } = room
  const cls = occupied && category ? category.toLowerCase() : ''

  return (
    <div className={`room-box ${cls}`}>
      <span className="room-number">{id}</span>
      <div className="room-tooltip">
        {occupied ? `${category} · since ${since}` : 'Vacant'}
      </div>
    </div>
  )
}

export default RoomCard
