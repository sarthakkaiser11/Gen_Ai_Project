import { useState } from 'react';
import { ChatHeader } from './components/ChatHeader';
import { ChatHistory } from './components/ChatHistory';
import { MessageList } from './components/MessageList';
import { ChatInput } from './components/ChatInput';
import { Message } from './components/types';
import { askQuestion } from './services/api';
export default function App() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      text: "Hello! I'm StartOut AI Assistant. I'm here to help you navigate complex regulatory questions around NBFCs, taxes, licenses, and data privacy in India. How can I assist you today?",
      sender: 'bot',
      timestamp: new Date(),
    }
  ]);

 const handleSendMessage = async (text: string) => {
    const userMessage: Message = {
      id: Date.now().toString(),
      text,
      sender: 'user',
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);

    // Simulate bot response
      try {
      const response = await askQuestion(text);
      if (response.success) {
        const botMessage: Message = {
          id: (Date.now() + 1).toString(),
          text: response.message,
          sender: 'bot',
          timestamp: new Date(),
        };
        setMessages(prev => [...prev, botMessage]);
      } else {
        // Handle API error
        const errorMessage: Message = {
          id: (Date.now() + 1).toString(),
          text: `Error: ${response.error}`,
          sender: 'bot',
          timestamp: new Date(),
        };
        setMessages(prev => [...prev, errorMessage]);
      }
    } catch (error) {
      console.error('Error:', error);
    }
  };

  return (
    <div className="flex h-screen bg-gray-900 text-white">
      <ChatHistory />
      <div className="flex-1 flex flex-col">
        <ChatHeader />
        <MessageList messages={messages} />
        <ChatInput onSend={handleSendMessage} />
      </div>
    </div>
  );
}