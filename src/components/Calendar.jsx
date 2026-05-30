import React, { useState } from 'react'

const MONTHS = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December'
]

const WEEKDAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

const Calendar = ({ sessions, selectedDate, onSelect }) => {
  const [viewDate, setViewDate] = useState(new Date(selectedDate || new Date()))
  
  const year = viewDate.getFullYear()
  const month = viewDate.getMonth()

  const firstDayOfMonth = new Date(year, month, 1)
  // Adjust getDay() so Monday = 0, Sunday = 6
  const startDay = (firstDayOfMonth.getDay() + 6) % 7
  const daysInMonth = new Date(year, month + 1, 0).getDate()

  const sessionMap = {}
  sessions.forEach(s => {
    if (!sessionMap[s.date]) {
      sessionMap[s.date] = { Client: 0, Worker: 0, Passer: 0 }
    }
    sessionMap[s.date][s.category]++
  })

  const changeMonth = (offset) => {
    setViewDate(new Date(year, month + offset, 1))
  }

  const cells = []
  for (let i = 0; i < startDay; i++) {
    cells.push(null)
  }
  for (let i = 1; i <= daysInMonth; i++) {
    cells.push(i)
  }

  const today = new Date().toISOString().split('T')[0]

  return (
    <div className="calendar">
      <div className="cal-header">
        <button className="cal-nav" onClick={() => changeMonth(-1)}>←</button>
        <div className="cal-title">{MONTHS[month]} {year}</div>
        <button className="cal-nav" onClick={() => changeMonth(1)}>→</button>
      </div>

      <div className="cal-grid">
        {WEEKDAYS.map(d => (
          <div key={d} className="cal-weekday">{d}</div>
        ))}
        {cells.map((day, i) => {
          if (day === null) return <div key={`blank-${i}`} className="cal-day empty" />
          
          const isoDate = `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`
          const hasData = sessionMap[isoDate]
          const isSelected = selectedDate === isoDate
          const isToday = today === isoDate

          return (
            <div
              key={isoDate}
              className={`cal-day ${isSelected ? 'selected' : ''} ${hasData ? 'has-data' : ''} ${isToday ? 'today' : ''}`}
              onClick={() => onSelect(isoDate)}
            >
              <span className="cal-num">{day}</span>
              <div className="cal-dots">
                {hasData?.Client > 0 && <span className="cal-dot client" />}
                {hasData?.Worker > 0 && <span className="cal-dot worker" />}
                {hasData?.Passer > 0 && <span className="cal-dot passer" />}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}

export default Calendar
