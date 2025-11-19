import { ChatHistoryItem } from './types';

export const ChatHistory = () => {
  const history: ChatHistoryItem[] = [
    {
      id: '1',
      title: 'NBFC Registration Process',
      preview: 'What licenses do I need for...',
      time: '2 hours ago'
    },
    {
      id: '2',
      title: 'Tax Compliance Query',
      preview: 'GST registration requirements...',
      time: 'Yesterday'
    },
    {
      id: '3',
      title: 'Data Privacy Laws',
      preview: 'GDPR compliance in India...',
      time: '2 days ago'
    },
    {
      id: '4',
      title: 'Startup Licenses',
      preview: 'Complete list of licenses...',
      time: '1 week ago'
    }
  ];

  return (
    <div className="w-64 bg-gray-800 text-white p-4 border-r border-gray-700">
      <div className="mb-4">
        <button className="w-full bg-blue-600 hover:bg-blue-700 text-white py-2 px-4 rounded">
          + New Chat
        </button>
      </div>
      <h2 className="font-semibold text-gray-400 mb-2">Chat History</h2>
      <div className="space-y-2">
        {history.map((item) => (
          <div key={item.id} className="p-2 hover:bg-gray-700 rounded cursor-pointer">
            <h3 className="font-medium">{item.title}</h3>
            <p className="text-sm text-gray-400">{item.preview}</p>
            <p className="text-xs text-gray-500">{item.time}</p>
          </div>
        ))}
      </div>
    </div>
  );
};