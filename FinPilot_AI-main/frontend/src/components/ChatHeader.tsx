export const ChatHeader = () => {
  return (
    <div className="bg-gray-800 text-white p-4 border-b border-gray-700">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 bg-blue-500 rounded-lg flex items-center justify-center">
            <span className="text-xl">🤖</span>
          </div>
          <div>
            <h1 className="font-bold text-lg">StartOut AI Assistant</h1>
            <p className="text-sm text-gray-300">Regulatory & Compliance Expert</p>
          </div>
        </div>
      </div>
    </div>
  );
};