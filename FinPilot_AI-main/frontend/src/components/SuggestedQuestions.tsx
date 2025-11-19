

export const SuggestedQuestions = ({ onQuestionClick }: { onQuestionClick: (text: string) => void }) => {
  const questions = [
    {
      category: 'Licenses',
      text: 'What licenses do I need to start my fintech startup?'
    },
    {
      category: 'NBFC',
      text: 'How to register an NBFC in India?'
    },
    {
      category: 'Taxes',
      text: 'GST registration process for startups'
    },
    {
      category: 'Privacy',
      text: 'Data privacy compliance requirements'
    }
  ];


  return (
    <div className="p-6">
      <h3 className="text-lg font-semibold text-gray-200 mb-4">Quick Questions</h3>
      <div className="grid gap-3">
        {questions.map((q, i) => (
          <button
            key={i}
            onClick={() => onQuestionClick(q.text)}
            className="text-left p-3 bg-gray-700 hover:bg-gray-600 rounded-lg border border-gray-600"
          >
            <span className="text-xs text-blue-400">{q.category}</span>
            <p className="text-sm text-gray-200">{q.text}</p>
          </button>
        ))}
      </div>
    </div>
  );
};