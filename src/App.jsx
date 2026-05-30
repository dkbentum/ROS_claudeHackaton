import { useState, useEffect } from 'react'
import './App.css'
import TabBar from './components/tabs/TabBar'
import Dashboard from './components/tabs/Dashboard'
import Console from './components/tabs/Console'
import Revenue from './components/tabs/Revenue'
import Sessions from './components/tabs/Sessions'
import Settings from './components/tabs/Settings'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// --- Mock Data ---

const MOCK_ROOMS = [
  { id: '101', occupied: true,  category: 'Client', since: '14:32' },
  { id: '102', occupied: false, category: null,     since: null },
  { id: '103', occupied: true,  category: 'Worker', since: '15:10' },
  { id: '104', occupied: false, category: null,     since: null },
  { id: '105', occupied: true,  category: 'Client', since: '12:45' },
  { id: '106', occupied: false, category: null,     since: null },
  { id: '107', occupied: true,  category: 'Passer', since: '16:02' },
  { id: '108', occupied: false, category: null,     since: null },
  { id: '109', occupied: false, category: null,     since: null },
  { id: '110', occupied: false, category: null,     since: null },
  { id: '201', occupied: true,  category: 'Client', since: '10:20' },
  { id: '202', occupied: true,  category: 'Client', since: '11:05' },
  { id: '203', occupied: false, category: null,     since: null },
  { id: '204', occupied: false, category: null,     since: null },
  { id: '205', occupied: true,  category: 'Worker', since: '09:15' }
]

const MOCK_HISTORY = [
  { id: 101, room: '101', category: 'Client', date: '2026-05-30', time: '08:15', duration: '2h 10m', duration_seconds: 7800 },
  { id: 102, room: '105', category: 'Worker', date: '2026-05-30', time: '09:30', duration: '15m 45s', duration_seconds: 945 },
  { id: 103, room: '201', category: 'Passer', date: '2026-05-30', time: '10:05', duration: '45s', duration_seconds: 45 },
  { id: 104, room: '103', category: 'Client', date: '2026-05-30', time: '11:20', duration: '3h 05m', duration_seconds: 11100 },
  { id: 105, room: '102', category: 'Worker', date: '2026-05-29', time: '14:20', duration: '20m 10s', duration_seconds: 1210 },
  { id: 106, room: '110', category: 'Client', date: '2026-05-29', time: '16:45', duration: '4h 12m', duration_seconds: 15120 },
  { id: 107, room: '204', category: 'Passer', date: '2026-05-28', time: '13:10', duration: '1m 20s', duration_seconds: 80 }
]

const DEFAULT_RATES = {
  '101': 150, '102': 150, '103': 150, '104': 180, '105': 180,
  '106': 120, '107': 120, '108': 120, '109': 200, '110': 200,
  '201': 250, '202': 300, '203': 300, '204': 350, '205': 350
}

function App() {
  const [activeTab, setActiveTab] = useState('Dashboard')
  const [rooms, setRooms] = useState(MOCK_ROOMS)
  const [history, setHistory] = useState(MOCK_HISTORY)
  const [lastUpdated, setLastUpdated] = useState(null)
  
  const [roomRates, setRoomRates] = useState(() => {
    try {
      const saved = localStorage.getItem('roomRates')
      return saved ? JSON.parse(saved) : DEFAULT_RATES
    } catch {
      return DEFAULT_RATES
    }
  })

  // Fetch full history on mount
  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const res = await fetch(`${API_URL}/api/history`)
        if (res.ok) {
          const data = await res.json()
          setHistory(prev => {
            const existingIds = new Set(prev.map(s => s.id))
            const newSessions = data.filter(s => !existingIds.has(s.id))
            return [...prev, ...newSessions]
          })
        }
      } catch (err) {
        console.error("Failed to fetch historical logs:", err)
      }
    }
    fetchHistory()
  }, [])

  useEffect(() => {
    const poll = async () => {
      try {
        const res = await fetch(`${API_URL}/api/rooms`)
        if (res.ok) {
          const data = await res.json()
          setRooms(data.rooms)
          
          // Merge new sessions, deduping by ID
          setHistory(prev => {
            const existingIds = new Set(prev.map(s => s.id))
            const newSessions = data.sessions.filter(s => !existingIds.has(s.id))
            return [...prev, ...newSessions]
          })
          
          setLastUpdated(new Date().toLocaleTimeString())
        }
      } catch (err) {
        // Silently fail, keep mock data
      }
    }

    const interval = setInterval(poll, 5000)
    return () => clearInterval(interval)
  }, [])

  const handleRatesChange = (newRates) => {
    setRoomRates(newRates)
    localStorage.setItem('roomRates', JSON.stringify(newRates))
  }

  const TABS = { Dashboard, Console, Revenue, Sessions, Settings }
  const ActiveTabComponent = TABS[activeTab]

  const tabProps = {
    Dashboard: { rooms, lastUpdated },
    Console: { apiUrl: API_URL },
    Revenue: { history, roomRates },
    Sessions: { history, apiUrl: API_URL },
    Settings: { roomRates, onRatesChange: handleRatesChange }
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>Room Occupancy System</h1>
        <div className="app-subtitle">Real-time presence monitoring & classification</div>
      </header>

      <TabBar active={activeTab} onChange={setActiveTab} />

      <main className="tab-content">
        <ActiveTabComponent {...tabProps[activeTab]} />
      </main>
    </div>
  )
}

export default App
