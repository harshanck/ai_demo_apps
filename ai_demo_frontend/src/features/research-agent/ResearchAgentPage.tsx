import { useCallback, useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import { useTheme } from '../../contexts/ThemeContext';
import { streamResearchReport } from '../../services/researchAgentService';
import remarkGfm from 'remark-gfm';

const ResearchAgentPage: React.FC = () => {
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();
  const isDark = theme === 'dark';

  const [query, setQuery] = useState('');
  const [currentStatus, setCurrentStatus] = useState(
    'Status updates will appear here once you run research.'
  );
  const [report, setReport] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [isStreaming, setIsStreaming] = useState(false);
  const [stage, setStage] = useState<'idle' | 'streaming'>('idle');
  const controllerRef = useRef<AbortController | null>(null);

  useEffect(() => {
    return () => {
      controllerRef.current?.abort();
    };
  }, []);

  const handleStreamStatus = useCallback((message: string) => {
    setCurrentStatus(message);
  }, []);

  const handleStreamReport = useCallback((payload: string) => {
    setReport(payload);
  }, []);

  const handleStreamError = useCallback((message: string) => {
    setErrorMessage(message);
    setIsStreaming(false);
    controllerRef.current = null;
    setStage('idle');
  }, []);

  const handleStreamComplete = useCallback(() => {
    setIsStreaming(false);
    controllerRef.current = null;
    setStage('idle');
  }, []);

  const startResearch = async () => {
    if (!query.trim() || isStreaming) return;
    controllerRef.current?.abort();
    const controller = new AbortController();
    controllerRef.current = controller;
    setCurrentStatus('Starting research...');
    setReport(null);
    setErrorMessage(null);
    setStage('streaming');
    setIsStreaming(true);

    try {
      await streamResearchReport(query.trim(), {
        signal: controller.signal,
        onStatus: handleStreamStatus,
        onReport: handleStreamReport,
        onError: handleStreamError,
        onComplete: handleStreamComplete,
      });
    } catch (error) {
      if (error instanceof DOMException && error.name === 'AbortError') {
        setIsStreaming(false);
        return;
      }
      const message = error instanceof Error ? error.message : 'Research request failed';
      setErrorMessage(message);
      setIsStreaming(false);
      controllerRef.current = null;
      setStage('idle');
    }
  };

  return (
    <div className={`flex flex-col min-h-screen transition-colors duration-200 ${isDark ? 'bg-gray-900 text-white' : 'bg-gray-50 text-gray-900'}`}>
      <header className="border-b border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 shadow-sm">
        <div className="px-8">
          <div className="w-full flex items-center justify-between py-4">
            <div className="flex items-center min-w-0">
              <button
                onClick={() => navigate('/')}
                className="mr-3 p-1 rounded-full text-gray-500 hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors"
                aria-label="Back to dashboard"
              >
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  className="h-6 w-6"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                </svg>
              </button>
              <h1 className="ml-2 text-xl font-semibold text-gray-900 dark:text-white truncate">
                Research Agent
              </h1>
            </div>
            <div className="flex items-center space-x-3 ml-4">
              <button
                onClick={toggleTheme}
                className="flex-shrink-0 p-2 rounded-full bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 hover:bg-gray-300 dark:hover:bg-gray-600 transition-colors"
                aria-label="Toggle theme"
              >
                {theme === 'dark' ? (
                  <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z" />
                  </svg>
                ) : (
                  <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z" />
                  </svg>
                )}
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="flex-1 overflow-y-auto p-6">
        <div className="max-w-5xl mx-auto space-y-6">
          <section className="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-2xl shadow-sm transition-colors duration-200">
            <div className="p-6 space-y-5">
              {stage === 'idle' ? (
                <>
                  <div className="flex items-start justify-between gap-4">
                    <div>
                      <p className="text-sm font-medium text-gray-500 dark:text-gray-400">Research prompt</p>
                      <h2 className="text-2xl font-semibold text-gray-900 dark:text-white">Ask the Research Agent</h2>
                    </div>
                  </div>

                  <div>
                    <textarea
                      rows={4}
                      value={query}
                      onChange={(event) => setQuery(event.target.value)}
                      className="w-full border border-gray-300 dark:border-gray-600 rounded-2xl px-4 py-3 text-base leading-relaxed bg-white dark:bg-gray-900 text-gray-900 dark:text-gray-100 focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:border-transparent transition-colors duration-200 resize-none shadow-sm"
                      placeholder="Describe what you need to research..."
                      disabled={isStreaming}
                    />
                  </div>

                  <div className="flex flex-col gap-3">
                    <button
                      onClick={startResearch}
                      disabled={!query.trim() || isStreaming}
                      className={`h-12 px-6 rounded-xl font-semibold transition-all duration-200 flex items-center justify-center ${
                        !query.trim() || isStreaming
                          ? 'bg-gray-300 dark:bg-gray-700 text-gray-500 dark:text-gray-400 cursor-not-allowed'
                          : 'bg-gradient-to-r from-emerald-500 to-teal-600 text-white hover:from-emerald-600 hover:to-teal-700 shadow-lg'
                      }`}
                    >
                      Run research
                    </button>
                    {errorMessage && (
                      <p className="text-sm text-red-600 dark:text-red-400">Error: {errorMessage}</p>
                    )}
                  </div>
                </>
              ) : (
                <div className="flex flex-col items-center justify-center gap-5 py-10">
                  <div className="flex items-center justify-center">
                    <span className="h-16 w-16 animate-spin rounded-full border-4 border-emerald-500 border-t-transparent" />
                  </div>
                  <div className="text-center space-y-2 px-4">
                    <p className="text-base font-medium text-gray-800 dark:text-gray-100">{currentStatus}</p>
                    {errorMessage && (
                      <p className="text-sm text-red-600 dark:text-red-400">{errorMessage}</p>
                    )}
                  </div>
                </div>
              )}
            </div>
          </section>

          {report && (
            <section className="space-y-3">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 dark:text-white">Report</h3>
                  <p className="text-sm text-gray-500 dark:text-gray-400">Here are the findings from the research:</p>
                </div>
              </div>
              <div className="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-2xl shadow-sm p-6 min-h-[220px]">
                <div className="text-sm leading-relaxed text-gray-800 dark:text-gray-100 space-y-3">
                  <ReactMarkdown
                    remarkPlugins={[remarkGfm]}
                    components={{
                      a: ({ href, children }) => (
                        <a
                          href={href}
                          target="_blank"
                          rel="noreferrer"
                          className="text-blue-600 dark:text-blue-400 hover:underline font-medium"
                        >
                          {children}
                        </a>
                      ),
                    }}
                  >
                    {report}
                  </ReactMarkdown>
                </div>
              </div>
            </section>
          )}
        </div>
      </main>
    </div>
  );
};

export default ResearchAgentPage;
