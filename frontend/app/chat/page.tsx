'use client';

import { useState, FormEvent, ChangeEvent } from 'react';
import Link from 'next/link';
import axios, { AxiosError } from 'axios';
import DiceRoller from '@/components/DiceRoller';

type AgentType = 'dm' | 'rules' | 'narrator' | 'character';

const AGENT_OPTIONS: { value: AgentType; label: string }[] = [
  { value: 'dm', label: 'DM Agent' },
  { value: 'rules', label: 'Rules Agent' },
  { value: 'narrator', label: 'Narrator Agent' },
  { value: 'character', label: 'Character Agent' },
];

interface ChatApiResponse {
  response: string;
}

interface ChatMessage {
  id: number;
  role: 'user' | 'assistant';
  content: string;
  agent: AgentType;
}

const API_BASE_URL = process.env.NEXT_PUBLIC_BACKEND_URL;
const CHAT_API_PATH = '/api/agents/chat/';

export default function ChatPage() {
  const [selectedAgent, setSelectedAgent] = useState<AgentType>('dm');
  const [message, setMessage] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string>('');
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError('');

    const trimmedMessage = message.trim();
    if (!trimmedMessage) {
      return;
    }

    const userMessage: ChatMessage = {
      id: Date.now(),
      role: 'user',
      content: trimmedMessage,
      agent: selectedAgent,
    };

    setMessages((previous) => [...previous, userMessage]);
    setMessage('');
    setIsLoading(true);

    try {
      const token = localStorage.getItem('token');

      const response = await axios.post<ChatApiResponse>(
        `${API_BASE_URL}${CHAT_API_PATH}`,
        {
          agent: selectedAgent,
          message: trimmedMessage,
        },
        {
          headers: token
            ? {
                Authorization: `Token ${token}`,
              }
            : undefined,
        },
      );

      const assistantMessage: ChatMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: response.data.response,
        agent: selectedAgent,
      };

      setMessages((previous) => [...previous, assistantMessage]);
    } catch (err) {
      const axiosError = err as AxiosError;
      setError(axiosError.message || 'Chat request failed');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div style={{ padding: '2rem', maxWidth: '1200px', margin: '0 auto' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1>Agent Chat</h1>
        <Link href="/">
          <button>Back to Home</button>
        </Link>
      </div>

      <div style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start', marginTop: '1rem' }}>
        <div style={{ flex: 1, minWidth: 0 }}>
          <form onSubmit={handleSubmit} style={{ marginBottom: '1rem' }}>
            <div style={{ marginBottom: '1rem' }}>
              <label htmlFor="agent-select">Agent:</label>
              <select
                id="agent-select"
                value={selectedAgent}
                onChange={(event: ChangeEvent<HTMLSelectElement>) =>
                  setSelectedAgent(event.target.value as AgentType)
                }
                style={{ marginLeft: '0.5rem', padding: '0.5rem' }}
              >
                {AGENT_OPTIONS.map((agent) => (
                  <option key={agent.value} value={agent.value}>
                    {agent.label}
                  </option>
                ))}
              </select>
            </div>

            <div style={{ display: 'flex', gap: '0.5rem' }}>
              <input
                type="text"
                value={message}
                onChange={(event: ChangeEvent<HTMLInputElement>) => setMessage(event.target.value)}
                placeholder="Write a message..."
                style={{ flex: 1, padding: '0.5rem' }}
                disabled={isLoading}
              />
              <button type="submit" disabled={isLoading || message.trim().length === 0}>
                {isLoading ? 'Sending...' : 'Send'}
              </button>
            </div>
          </form>

          {error && <p style={{ color: 'red' }}>{error}</p>}

          <div
            style={{
              border: '1px solid #ccc',
              borderRadius: '4px',
              padding: '1rem',
              minHeight: '280px',
            }}
          >
            {messages.length === 0 ? (
              <p>No messages yet.</p>
            ) : (
              messages.map((chatMessage) => (
                <div
                  key={chatMessage.id}
                  style={{
                    marginBottom: '0.75rem',
                    padding: '0.75rem',
                    backgroundColor: chatMessage.role === 'user' ? '#f4f4f4' : '#ffffff',
                    border: '1px solid #e5e5e5',
                    borderRadius: '4px',
                  }}
                >
                  <p style={{ margin: 0 }}>
                    <strong>{chatMessage.role === 'user' ? 'You' : 'Agent'}</strong>
                    {' · '}
                    {chatMessage.agent}
                  </p>
                  <p style={{ marginBottom: 0 }}>{chatMessage.content}</p>
                </div>
              ))
            )}
          </div>
        </div>

        <aside style={{ width: '320px', flexShrink: 0 }}>
          <DiceRoller />
        </aside>
      </div>
    </div>
  );
}