'use client';

import { useState } from 'react';

interface Novel {
  id: number;
  title: string;
}

interface Message {
  role: 'user' | 'ai';
  text: string;
}

interface ChatCanvasProps {
    activeNovel: Novel | null;
}

export default function ChatCanvas({ activeNovel }: ChatCanvasProps) {
  const [messages, setMessages] = useState<Message[]>([
      { role: 'ai', text: '欢迎使用AI小说创作助手！请选择一个项目，然后下达您的创作指令。' }
  ]);
  const [input, setInput] = useState('');
  const [isSending, setIsSending] = useState(false);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || !activeNovel) {
        if (!activeNovel) alert('请先从左侧选择一个项目。');
        return;
    }

    const userMessage: Message = { role: 'user', text: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsSending(true);

    try {
        const response = await fetch('http://localhost:8000/api/v1/assistant/command', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ novel_id: activeNovel.id, command: input }),
        });
        const data = await response.json();
        const aiMessage: Message = { role: 'ai', text: data.response };
        setMessages(prev => [...prev, aiMessage]);
    } catch (error) {
        const errorMessage: Message = { role: 'ai', text: 'Sorry, an error occurred.' };
        setMessages(prev => [...prev, errorMessage]);
        console.error('Error sending command:', error);
    } finally {
        setIsSending(false);
    }
  };

  return (
    <main className="flex-1 flex flex-col bg-gray-50 p-6">
      <div className="flex-1 overflow-y-auto pr-4">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">
            创作画布 {activeNovel ? `- ${activeNovel.title}` : ''}
        </h2>
        <div className="space-y-6">
            {messages.map((msg, index) => (
                <div key={index} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                    <div className={`max-w-lg px-4 py-3 rounded-2xl ${msg.role === 'user' ? 'bg-blue-600 text-white' : 'bg-white text-gray-800 border border-gray-200'}`}>
                        <p style={{whiteSpace: 'pre-wrap'}}>{msg.text}</p>
                    </div>
                </div>
            ))}
        </div>
      </div>
      <div className="mt-6">
        <form onSubmit={handleSendMessage} className="relative">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleSendMessage(e);
                }
            }}
            disabled={!activeNovel || isSending}
            className="w-full h-24 p-4 pr-16 text-sm border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100"
            placeholder={activeNovel ? "输入您的创作指令或内容..." : "请先选择一个项目..."}
          />
          <button 
            type="submit"
            disabled={!activeNovel || isSending}
            className="absolute right-3 top-1/2 -translate-y-1/2 bg-blue-600 hover:bg-blue-700 text-white p-2.5 rounded-md disabled:bg-gray-400"
          >
            {isSending ? <div className="w-5 h-5 border-t-2 border-white rounded-full animate-spin" /> : <span className="text-lg">➢</span>}
          </button>
        </form>
      </div>
    </main>
  );
} 