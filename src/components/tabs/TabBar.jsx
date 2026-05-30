import React from 'react'

const TabBar = ({ active, onChange }) => {
  const tabs = ['Dashboard', 'Console', 'Revenue', 'Sessions', 'Settings']

  return (
    <nav className="tab-bar">
      {tabs.map(tab => (
        <button
          key={tab}
          className={`tab-btn ${active === tab ? 'active' : ''}`}
          onClick={() => onChange(tab)}
        >
          {tab}
        </button>
      ))}
    </nav>
  )
}

export default TabBar
