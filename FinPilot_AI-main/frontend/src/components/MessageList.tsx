import { Message } from './types';
import { SuggestedQuestions } from './SuggestedQuestions';

interface MessageListProps {
  messages: Message[];
  onQuestionClick?: (text: string) => void;
}

export const MessageList = ({ messages, onQuestionClick }: MessageListProps) => {
  return (
    <div className="flex-1 overflow-y-auto bg-gray-900">
      {messages.length <= 1 ? (
        <div className="flex items-center justify-center h-full">
          <SuggestedQuestions onQuestionClick={onQuestionClick || (() => {})} />
        </div>
      ) : (
        <div className="p-4 space-y-4">
          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.sender === 'bot' ? 'justify-start' : 'justify-end'}`}
            >
              <div
                className={`max-w-xs md:max-w-md lg:max-w-lg rounded-lg p-3 ${
                  message.sender === 'bot' 
                    ? 'bg-gray-700 text-white' 
                    : 'bg-blue-600 text-white'
                }`}
              >
                <p>{message.text}</p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};