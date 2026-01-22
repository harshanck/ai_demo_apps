import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider } from './contexts/ThemeContext';
import Dashboard from './components/Dashboard';
import BIChatPage from './features/bi-chatbot/ChatPage';
import KbChatPage from './features/kb-chatbot/KbChatPage';
import AISearchPage from './features/ai-search';
import ResearchAgentPage from './features/research-agent/ResearchAgentPage';

const AppContent = () => {
  return (
    <div className="min-h-screen bg-white dark:bg-gray-900 transition-colors duration-200">
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/business-intelligence-chat-bot" element={<BIChatPage />} />
        <Route path="/ai-search" element={<AISearchPage />} />
        <Route path="/kb-chatbot" element={<KbChatPage />} />
        <Route path="/research-agent" element={<ResearchAgentPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </div>
  );
};

function App() {
  return (
    <Router>
      <ThemeProvider>
        <AppContent />
      </ThemeProvider>
    </Router>
  );
}

export default App;
