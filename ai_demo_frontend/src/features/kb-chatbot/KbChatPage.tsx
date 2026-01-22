import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTheme } from '../../contexts/ThemeContext';
import { askKbQuestion, uploadPdf } from '../../services/kbChatService';
import KbChatBubble, { KbMessage } from './KbChatBubble';

interface Message extends KbMessage {}

const KbChatPage = () => {
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();

  const [file, setFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [isReady, setIsReady] = useState(false);
  const [phase, setPhase] = useState<'upload' | 'chat'>('upload');

  const [input, setInput] = useState('');
  const [isSending, setIsSending] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);

  const endRef = useRef<HTMLDivElement | null>(null);
  const inputRef = useRef<HTMLTextAreaElement | null>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isUploading]);

  useEffect(() => {
    if (phase === 'chat') inputRef.current?.focus();
  }, [phase]);

  const onUpload = async () => {
    if (!file) return;
    setIsUploading(true);
    setIsReady(false);
    try {
      await uploadPdf(file);
      setIsReady(true);
      setPhase('chat');
      setMessages(prev => ([
        ...prev,
        { id: `sys-${Date.now()}`, role: 'assistant', content: 'Document uploaded and processed. Ask your questions!' }
      ]));
    } catch (e) {
      const msg = e instanceof Error ? e.message : 'Upload failed';
      setMessages(prev => ([...prev, { id: `err-${Date.now()}`, role: 'assistant', content: `Upload error: ${msg}` }]));
    } finally {
      setIsUploading(false);
    }
  };

  const onSend = async () => {
    const question = input.trim();
    if (!question || !isReady || isSending) return;
    const uid = `u-${Date.now()}`;
    setMessages(prev => ([...prev, { id: uid, role: 'user', content: question }]));
    setInput('');
    setIsSending(true);
    try {
      const answer = await askKbQuestion(question);
      setMessages(prev => ([...prev, { id: `a-${Date.now()}`, role: 'assistant', content: answer }]));
    } catch (e) {
      const msg = e instanceof Error ? e.message : 'Query failed';
      setMessages(prev => ([...prev, { id: `err-${Date.now()}`, role: 'assistant', content: `Error: ${msg}` }]));
    } finally {
      setIsSending(false);
    }
  };

  const onKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      onSend();
    }
  };

  const isDark = theme === 'dark';

  return (
    <div className="min-h-screen flex flex-col bg-white dark:bg-gray-900">
      <header className="border-b border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 shadow-sm">
        <div className="px-8">
          <div className="w-full flex items-center justify-between py-4 border-b border-gray-200 dark:border-gray-700">
            <div className="flex items-center">
              <button
                onClick={() => navigate('/')}
                className="mr-3 p-1 rounded-full text-gray-500 hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors"
                aria-label="Back to dashboard"
              >
                <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 19l-7-7m0 0l7-7m-7 7h18" />
                </svg>
              </button>
              <h1 className="ml-2 text-lg font-semibold text-gray-900 dark:text-white">Knowledge Base Chatbot</h1>
            </div>
            <div className="flex items-center space-x-2">
              <button
                onClick={() => { setMessages([]); setInput(''); setIsReady(false); setFile(null); setPhase('upload'); }}
                className="whitespace-nowrap px-4 py-2 text-sm font-medium bg-gray-200 dark:bg-gray-700 text-gray-800 dark:text-gray-200 hover:bg-gray-300 dark:hover:bg-gray-600 rounded-md transition-colors duration-200"
              >
                Reset
              </button>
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

      <main className="flex-1 max-w-4xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 flex flex-col">
        {phase === 'upload' ? (
          <div className="flex-1 flex items-center justify-center">
            <div className={`w-full max-w-2xl rounded-2xl p-6 border ${isDark ? 'border-gray-700 bg-gray-800' : 'border-gray-200 bg-white'}`}>
              <h2 className={`text-lg font-semibold mb-3 ${isDark ? 'text-white' : 'text-gray-900'}`}>Upload a PDF</h2>
              <p className={`text-sm mb-4 ${isDark ? 'text-gray-400' : 'text-gray-500'}`}>Select a PDF to process, then you can chat about its contents.</p>
              <div className="flex items-center gap-3">
                <input
                  type="file"
                  accept="application/pdf"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                  disabled={isUploading}
                  className="block w-full text-sm text-gray-700 dark:text-gray-200 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100 dark:file:bg-indigo-900/40 dark:file:text-indigo-300"
                />
                <button
                  onClick={onUpload}
                  disabled={!file || isUploading}
                  className={`px-4 py-2 rounded-lg text-white ${(!file || isUploading) ? 'opacity-50 cursor-not-allowed' : ''} ${isDark ? 'bg-indigo-600 hover:bg-indigo-700' : 'bg-indigo-600 hover:bg-indigo-700'}`}
                >
                  {isUploading ? 'Uploading...' : 'Upload PDF'}
                </button>
              </div>
              {isUploading && (
                <div className="mt-3">
                  <div className="flex items-center text-sm text-gray-600 dark:text-gray-300">
                    <svg className="animate-spin h-5 w-5 text-indigo-600 mr-2" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z"></path>
                    </svg>
                    <span>Processing your document. This may take a moment...</span>
                  </div>
                  <div className="mt-3 h-2 w-full rounded-full bg-gray-200 dark:bg-gray-700 kb-progress-track">
                    <div className="kb-progress-bar w-1/3 bg-indigo-600 rounded-full"></div>
                  </div>
                </div>
              )}
            </div>
          </div>
        ) : (
          <>
            <div className={`flex-1 overflow-y-auto rounded-xl p-4 mb-4 ${isDark ? 'bg-gray-800' : 'bg-gray-50'}`}>
              {messages.length === 0 ? (
                <div className="text-center text-gray-500 dark:text-gray-400 mt-10">You can now ask questions about the uploaded document.</div>
              ) : (
                <div className="space-y-3">
                  {messages.map(m => (
                    <KbChatBubble key={m.id} message={m} isDark={isDark} />
                  ))}
                  {isSending && (
                    <div className="flex justify-start mb-1">
                      <div className="bg-white dark:bg-gray-700 rounded-2xl rounded-bl-none px-4 py-3 shadow-sm border border-gray-200 dark:border-gray-600">
                        <div className="flex space-x-2">
                          <div className="w-2 h-2 bg-gray-400 dark:bg-gray-300 rounded-full animate-bounce"></div>
                          <div className="w-2 h-2 bg-gray-400 dark:bg-gray-300 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                          <div className="w-2 h-2 bg-gray-400 dark:bg-gray-300 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                        </div>
                      </div>
                    </div>
                  )}
                  <div ref={endRef} />
                </div>
              )}
            </div>

            <div className="bg-white dark:bg-gray-800 border-t border-gray-200 dark:border-gray-700 shadow-lg transition-colors duration-200 rounded-xl">
              <div className="max-w-5xl mx-auto px-4 py-4">
                <div className="flex items-end space-x-3">
                  <div className="flex-1 relative flex items-center">
                    <div className="relative w-full">
                      <textarea
                        ref={inputRef}
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyDown={onKeyDown}
                        className="w-full min-h-[48px] max-h-32 border border-gray-300 dark:border-gray-600 rounded-lg px-4 py-3 pr-16 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 placeholder-gray-500 dark:placeholder-gray-400 transition-colors duration-200"
                        placeholder="Type your message..."
                        rows={1}
                        disabled={!isReady || isSending}
                      />
                      <div className="absolute right-3 bottom-2.5 text-xs text-gray-500 dark:text-gray-400">
                        {input.length > 0 && `${input.length}`}
                      </div>
                    </div>
                  </div>
                  <div className="flex-shrink-0">
                    <button
                      onClick={onSend}
                      disabled={!isReady || isSending || !input.trim()}
                      className={`h-12 px-4 rounded-xl font-medium transition-all duration-200 flex items-center justify-center ${
                        (!isReady || isSending || !input.trim())
                          ? 'bg-gray-300 dark:bg-gray-600 text-gray-500 dark:text-gray-400 cursor-not-allowed'
                          : 'bg-gradient-to-r from-blue-500 to-purple-600 text-white hover:from-blue-600 hover:to-purple-700 shadow-md hover:shadow-lg transform hover:-translate-y-0.5 active:translate-y-0 active:shadow-md'
                      }`}
                    >
                      <svg className="w-5 h-5 transform rotate-90" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                      </svg>
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </>
        )}
      </main>
    </div>
  );
};

export default KbChatPage;
