import { useState, useRef, useEffect } from 'react';
import { useTheme } from '../../contexts/ThemeContext';
import { searchProducts, uploadImage } from '../../services/searchService';
import SearchResults from './SearchResults';
import './search-page.css';

const SearchPage = () => {
  const { theme, toggleTheme } = useTheme();
  const [query, setQuery] = useState('');
  const [isSearching, setIsSearching] = useState(false);
  const [searchResults, setSearchResults] = useState(null);
  const [chatHistory, setChatHistory] = useState([]);

  const clearSearch = () => {
    setSearchResults(null);
    setChatHistory([]);
    setQuery('');
    setShowResults(false);
    setIsSearching(false);
    setIsLoading(false);
  };

  const [showResults, setShowResults] = useState(false);
  const formContainerRef = useRef(null);
  const [isLoading, setIsLoading] = useState(false);
  const fileInputRef = useRef(null);

  useEffect(() => {
    if (searchResults || chatHistory.length > 0) {
      setShowResults(true);
    }
  }, [searchResults, chatHistory]);

  const handleImageUpload = async (file) => {
    if (!file) return;

    const tempId = `img-${Date.now()}`;
    const previewUrl = URL.createObjectURL(file);

    setChatHistory(prev => ([
      {
        id: tempId,
        query: 'Image search',
        results: null,
        timestamp: new Date().toISOString(),
        isImageSearch: true,
        imageUrl: previewUrl,
        pending: true
      },
      ...prev,
    ]));

    setIsSearching(true);
    setIsLoading(true);
    setShowResults(true);

    try {
      const results = await uploadImage(file);
      setSearchResults(results);
      setChatHistory(prev => prev.map(msg =>
        msg.id === tempId
          ? { ...msg, results, pending: false }
          : msg
      ));
    } catch (error) {
      console.error('Image upload failed:', error);
      setChatHistory(prev => prev.map(msg =>
        msg.id === tempId
          ? { ...msg, pending: false, error: 'Image upload failed' }
          : msg
      ));
    } finally {
      setIsSearching(false);
      setIsLoading(false);
    }
  };

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      handleImageUpload(file);
    }
    e.target.value = null;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    const searchQuery = query;
    setIsSearching(true);
    setIsLoading(true);
    setShowResults(true);
    setQuery('');

    try {
      const results = await searchProducts(searchQuery);
      setSearchResults(results);
      setChatHistory(prev => [{
        query: searchQuery,
        results,
        timestamp: new Date().toISOString()
      }, ...prev]);
    } catch (error) {
      console.error('Search failed:', error);
    } finally {
      setIsSearching(false);
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const showInitialState = !showResults && chatHistory.length === 0 && !searchResults;

  return (
    <div className="search-container">
      <header className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
        <div className="px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center">
              <button
                onClick={() => window.history.back()}
                className="p-2 rounded-full text-gray-500 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
                aria-label="Back to dashboard"
              >
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  className="h-5 w-5"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M10 19l-7-7m0 0l7-7m-7 7h18"
                  />
                </svg>
              </button>
              <div className="flex-shrink-0 flex items-center ml-4">
                <h1 className="text-lg font-semibold text-gray-900 dark:text-white">
                  AI Product Search
                </h1>
              </div>
            </div>
            <div className="flex items-center space-x-2">
              <button
                onClick={clearSearch}
                disabled={!searchResults && chatHistory.length === 0}
                className={`px-3 py-1.5 text-sm font-medium rounded-lg transition-colors ${!searchResults && chatHistory.length === 0
                  ? 'bg-gray-100 text-gray-400 cursor-not-allowed dark:bg-gray-700 dark:text-gray-500'
                  : 'bg-red-100 text-red-700 hover:bg-red-200 dark:bg-red-900/30 dark:text-red-400 dark:hover:bg-red-900/50'
                  }`}
              >
                Clear
              </button>
              <button
                onClick={toggleTheme}
                className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-200 hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
                aria-label="Toggle theme"
              >
                {theme === 'dark' ? (
                  <svg
                    xmlns="http://www.w3.org/2000/svg"
                    className="h-5 w-5"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707"
                    />
                  </svg>
                ) : (
                  <svg
                    xmlns="http://www.w3.org/2000/svg"
                    className="h-5 w-5"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"
                    />
                  </svg>
                )}
              </button>
            </div>
          </div>
        </div>
      </header>

      {showInitialState ? (
        <div className="search-initial-state">
          <div className="max-w-2xl w-full px-4">
            <div className="text-center mb-8">
              <h2 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
                AI Product Search
              </h2>
              <p className="text-gray-600 dark:text-gray-300">
                Ask me anything about our products and I'll help you find what you're looking for.
              </p>
            </div>
            <form onSubmit={handleSubmit} className="search-form">
              <div className="search-input-container">
                <button
                  type="button"
                  onClick={() => fileInputRef.current?.click()}
                  className="search-icon"
                  disabled={isSearching}
                  aria-label="Upload image"
                  style={{
                    background: 'none',
                    border: 'none',
                    padding: 0,
                    margin: 0,
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: isSearching ? '#9ca3af' : '#6b7280'
                  }}
                >
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
                    <circle cx="8.5" cy="8.5" r="1.5"></circle>
                    <polyline points="21 15 16 10 5 21"></polyline>
                  </svg>
                </button>
                <input
                  type="text"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Describe what you need..."
                  className="search-input"
                  disabled={isSearching}
                />
                <input
                  type="file"
                  ref={fileInputRef}
                  accept="image/*"
                  className="hidden"
                  onChange={handleFileChange}
                  disabled={isSearching}
                />
                <div className="search-actions">
                  <button
                    type="submit"
                    className="search-button"
                    disabled={!query.trim() || isSearching}
                  >
                    {isSearching ? (
                      <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    ) : (
                      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <line x1="22" y1="2" x2="11" y2="13"></line>
                        <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                      </svg>
                    )}
                  </button>
                </div>
              </div>
            </form>
          </div>
        </div>
      ) : (
        <div className="search-layout">
          {/* Left Panel - Chat */}
          <div className="chat-container">
            <div className="chat-messages">
              {chatHistory.map((chat, index) => (
                <div key={chat.id || index} className="chat-message">
                  <div className="message user-message">
                    <div className="message-content">
                      {chat.isImageSearch && chat.imageUrl ? (
                        <img
                          src={chat.imageUrl}
                          alt="Uploaded preview"
                          className="uploaded-image-preview"
                          onError={(e) => { e.target.style.opacity = 0; }}
                        />
                      ) : (
                        chat.query
                      )}
                    </div>
                  </div>
                  <div className="message bot-message">
                    <div className="message-content">
                      {chat.error ? (
                        <span style={{ color: '#ef4444' }}>{chat.error}</span>
                      ) : Array.isArray(chat.results) ? (
                        <>Found {chat.results.length} results for your search.</>
                      ) : (
                        <>Processing{chat.isImageSearch ? ' image' : ''}...</>
                      )}
                    </div>
                  </div>
                </div>
              ))}
              {isSearching && (
                <div className="chat-message">
                  <div className="message bot-message">
                    <div className="typing-indicator">
                      <span></span>
                      <span></span>
                      <span></span>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Search Input at the bottom of chat */}
            <div className="search-form-container">
              <form onSubmit={handleSubmit} className="search-form">
                <div className="search-input-container">
                  <button
                    type="button"
                    onClick={() => fileInputRef.current?.click()}
                    className="search-icon"
                    disabled={isSearching}
                    aria-label="Upload image"
                    style={{
                      background: 'none',
                      border: 'none',
                      padding: 0,
                      margin: 0,
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: isSearching ? '#9ca3af' : '#6b7280'
                    }}
                  >
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                      <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
                      <circle cx="8.5" cy="8.5" r="1.5"></circle>
                      <polyline points="21 15 16 10 5 21"></polyline>
                    </svg>
                  </button>
                  <input
                    type="text"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder="Ask a follow-up question..."
                    className="search-input"
                    disabled={isSearching}
                  />
                  <input
                    type="file"
                    ref={fileInputRef}
                    accept="image/*"
                    className="hidden"
                    onChange={handleFileChange}
                    disabled={isSearching}
                  />
                  <div className="search-actions">
                    <button
                      type="submit"
                      className="search-button"
                      disabled={!query.trim() || isSearching}
                    >
                      {isSearching ? (
                        <div className="flex space-x-1">
                          <div className="w-1.5 h-1.5 bg-white rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                          <div className="w-1.5 h-1.5 bg-white rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                          <div className="w-1.5 h-1.5 bg-white rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                        </div>
                      ) : (
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                          <line x1="22" y1="2" x2="11" y2="13"></line>
                          <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                        </svg>
                      )}
                    </button>
                  </div>
                </div>
              </form>
            </div>
          </div>

          {/* Right Panel - Results */}
          <div className="search-results-container">
            {isLoading ? (
              <div className="loading-overlay">
                <div className="loading-spinner"></div>
                <p>Searching for products...</p>
              </div>
            ) : null}
            <div className="results-area">
              <SearchResults results={searchResults} isSearching={isSearching} />
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default SearchPage;
