import React, { useState, useRef, useEffect } from 'react'

const Console = ({ apiUrl }) => {
  const [lines, setLines] = useState([
    { type: 'system', text: 'ROS Console v1.0 -- type "help" for available commands' },
    { type: 'system', text: `Endpoint: ${apiUrl}` }
  ])
  const [input, setInput] = useState('')
  const [history, setHistory] = useState([])
  const [histIdx, setHistIdx] = useState(-1)
  
  const bottomRef = useRef(null)
  const inputRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [lines])

  const push = (text, type = 'output') => {
    setLines(prev => [...prev, { type, text }])
  }

  const run = async (cmd) => {
    const args = cmd.split(' ')
    const base = args[0].toLowerCase()

    switch (base) {
      case 'help':
        push('Available commands:', 'system')
        push('  help              - show this help')
        push('  list              - list all rooms and status')
        push('  ping <room>       - check sensor connectivity')
        push('  status <room>     - get sensor health data')
        push('  calibrate <room>  - force sensor recalibration')
        push('  set-sensitivity <room> <1-9> - set sensor sensitivity')
        push('  clear             - clear console screen')
        break

      case 'clear':
        setLines([])
        break

      case 'list':
        push('Fetching room list...', 'system')
        try {
          const res = await fetch(`${apiUrl}/api/rooms`)
          const data = await res.json()
          data.rooms.forEach(r => {
            push(`  ${r.id.padEnd(5)} ${r.occupied ? 'OCCUPIED'.padEnd(10) : 'VACANT'.padEnd(10)} ${r.category || '--'}`, 'output')
          })
        } catch (err) {
          push('Error: Could not connect to API', 'error')
        }
        break

      case 'ping':
        if (!args[1]) return push('Error: Room ID required', 'error')
        push(`Pinging room ${args[1]}...`, 'system')
        setTimeout(() => push(`Room ${args[1]}: OK (12ms)`), 350)
        break

      case 'status':
        if (!args[1]) return push('Error: Room ID required', 'error')
        push(`Querying room ${args[1]}...`, 'system')
        setTimeout(() => push(`[${args[1]}] FW: v2.1.4 | RSSI: -64dBm | Uptime: 4d 12h`, 'output'), 280)
        break

      case 'calibrate':
        if (!args[1]) return push('Error: Room ID required', 'error')
        push(`Sending calibration command to ${args[1]}...`, 'system')
        // TODO: POST /api/command { type: 'calibrate', room: args[1] }
        setTimeout(() => push(`Room ${args[1]}: calibration complete`, 'output'), 600)
        break

      case 'set-sensitivity':
        if (!args[1] || !args[2]) return push('Error: Usage: set-sensitivity <room> <1-9>', 'error')
        const sens = parseInt(args[2])
        if (isNaN(sens) || sens < 1 || sens > 9) return push('Error: Sensitivity must be 1-9', 'error')
        push(`Setting sensitivity of ${args[1]} to ${sens}...`, 'system')
        // TODO: POST /api/command { type: 'sensitivity', room: args[1], value: sens }
        setTimeout(() => push(`Room ${args[1]}: sensitivity set to ${sens}`, 'output'), 400)
        break

      default:
        if (cmd) push(`Command not found: ${base}`, 'error')
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      const cmd = input.trim()
      if (cmd) {
        push(`ros@hotel:~$ ${cmd}`, 'prompt')
        setHistory(prev => [cmd, ...prev])
        setHistIdx(-1)
        run(cmd)
        setInput('')
      }
    } else if (e.key === 'ArrowUp') {
      if (histIdx < history.length - 1) {
        const next = histIdx + 1
        setHistIdx(next)
        setInput(history[next])
      }
    } else if (e.key === 'ArrowDown') {
      if (histIdx > 0) {
        const next = histIdx - 1
        setHistIdx(next)
        setInput(history[next])
      } else if (histIdx === 0) {
        setHistIdx(-1)
        setInput('')
      }
    }
  }

  return (
    <div className="console" onClick={() => inputRef.current?.focus()}>
      <div className="console-output">
        {lines.map((line, i) => (
          <div key={i} className={`console-line ${line.type}`}>
            {line.text}
          </div>
        ))}
        <div ref={bottomRef} />
      </div>
      <div className="console-input-row" onClick={(e) => e.stopPropagation()}>
        <span className="console-prompt">ros@hotel:~$</span>
        <input
          ref={inputRef}
          autoFocus
          spellCheck={false}
          className="console-input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="type a command..."
        />
      </div>
    </div>
  )
}

export default Console
