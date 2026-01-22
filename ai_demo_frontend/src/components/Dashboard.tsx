import { useNavigate } from 'react-router-dom';
import { useTheme } from '../contexts/ThemeContext';

const Dashboard = () => {
  const navigate = useNavigate();
  const { theme } = useTheme();
  const isDark = theme === 'dark';

  return (
    <div className={`min-h-screen p-8 transition-colors duration-200 ${isDark ? 'bg-gray-900 text-white' : 'bg-gray-50 text-gray-900'}`}>
      <div className="max-w-4xl mx-auto">
        <div className="flex justify-between items-center mb-8">
          <h1 className="text-3xl font-bold">Welcome</h1>
        </div>
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-2">
          <button
            onClick={() => navigate('/business-intelligence-chat-bot')}
            className={`p-6 rounded-lg shadow-md transition-all duration-200 transform hover:scale-105 ${
              isDark 
                ? 'bg-gray-800 hover:bg-gray-700 text-white' 
                : 'bg-white hover:bg-gray-50 text-gray-800 border border-gray-200'
            }`}
          >
            <h2 className="text-xl font-semibold mb-2">Business Intelligence Assistant</h2>
            <p className="text-sm">Click here to start chatting with our Business Intelligence AI Chatbot</p>
          </button>
          
          <button
            onClick={() => navigate('/ai-search')}
            className={`p-6 rounded-lg shadow-md transition-all duration-200 transform hover:scale-105 ${
              isDark 
                ? 'bg-indigo-900 hover:bg-indigo-800 text-white' 
                : 'bg-indigo-50 hover:bg-indigo-100 text-indigo-800 border border-indigo-200'
            }`}
          >
            <h2 className="text-xl font-semibold mb-2">AI Product Search</h2>
            <p className="text-sm">Search for products using natural language with our AI-powered search</p>
          </button>

          <button
            onClick={() => navigate('/kb-chatbot')}
            className={`p-6 rounded-lg shadow-md transition-all duration-200 transform hover:scale-105 ${
              isDark 
                ? 'bg-purple-900 hover:bg-purple-800 text-white' 
                : 'bg-purple-50 hover:bg-purple-100 text-purple-800 border border-purple-200'
            }`}
          >
            <h2 className="text-xl font-semibold mb-2">Knowledge Base Chatbot</h2>
            <p className="text-sm">Upload a PDF and ask questions about its content</p>
          </button>

          <button
            onClick={() => navigate('/research-agent')}
            className={`p-6 rounded-lg shadow-md transition-all duration-200 transform hover:scale-105 ${
              isDark
                ? 'bg-emerald-900 hover:bg-emerald-800 text-white'
                : 'bg-emerald-50 hover:bg-emerald-100 text-emerald-900 border border-emerald-200'
            }`}
          >
            <h2 className="text-xl font-semibold mb-2">Research Agent</h2>
            <p className="text-sm">Stream research updates and receive a final markdown report</p>
          </button>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
