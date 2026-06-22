import { MessageCircle, Send, X } from 'lucide-react'
import { useState } from 'react'

import { aiAPI } from '../../services/api'
import Spinner from '../common/Spinner'

export default function AIChatWidget() {
  const [open, setOpen] = useState(false)
  const [history, setHistory] = useState([])
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)

  const sendMessage = async (e) => {
    e.preventDefault()
    if (!message.trim()) return
    const userMessage = message.trim()
    setMessage('')
    setLoading(true)
    try {
      const data = await aiAPI.supportChat({ message: userMessage, conversation_history: history })
      setHistory(data.updated_history)
    } catch {
      setHistory((prev) => [
        ...prev,
        { role: 'user', content: userMessage },
        { role: 'assistant', content: "Sorry, I'm having trouble responding right now. Please try again shortly." },
      ])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="fixed bottom-6 right-6 z-40">
      {open ? (
        <div className="flex h-[28rem] w-80 flex-col rounded-lg border border-gray-200 bg-white shadow-xl">
          <div className="flex items-center justify-between border-b border-gray-100 bg-brand-500 px-4 py-3 text-white rounded-t-lg">
            <span className="font-medium">ShopAll Assistant</span>
            <button onClick={() => setOpen(false)}><X size={18} /></button>
          </div>
          <div className="flex-1 space-y-3 overflow-y-auto p-3">
            {history.length === 0 && (
              <p className="text-sm text-gray-400">Ask me about products, orders, or promo codes!</p>
            )}
            {history.map((turn, i) => (
              <div
                key={i}
                className={`max-w-[85%] rounded-lg px-3 py-2 text-sm ${
                  turn.role === 'user' ? 'ml-auto bg-brand-500 text-white' : 'bg-gray-100 text-gray-800'
                }`}
              >
                {turn.content}
              </div>
            ))}
            {loading && <Spinner size={18} />}
          </div>
          <form onSubmit={sendMessage} className="flex gap-2 border-t border-gray-100 p-2">
            <input
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              placeholder="Type a message…"
              className="input-field flex-1"
            />
            <button type="submit" className="btn-primary px-3"><Send size={16} /></button>
          </form>
        </div>
      ) : (
        <button
          onClick={() => setOpen(true)}
          className="flex h-14 w-14 items-center justify-center rounded-full bg-brand-500 text-white shadow-lg hover:bg-brand-600"
          aria-label="Open AI chat"
        >
          <MessageCircle size={26} />
        </button>
      )}
    </div>
  )
}
