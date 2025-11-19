export interface Message {
  id: string;
  text: string;
  sender: 'user' | 'bot';
  timestamp: Date;
}

export interface ChatHistoryItem {
  id: string;
  title: string;
  preview: string;
  time: string;
}