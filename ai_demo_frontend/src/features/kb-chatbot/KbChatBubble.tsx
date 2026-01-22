import React from 'react';

export type KbRole = 'user' | 'assistant';

export interface KbMessage {
  id: string;
  role: KbRole;
  content: string;
}

export const KbChatBubble: React.FC<{ message: KbMessage; isDark: boolean }> = ({ message, isDark }) => {
  const renderText = (text: string) => {
    const paragraphs = text.split(/\n{2,}/);
    return (
      <div>
        {paragraphs.map((para, idx) => {
          const lines = para.split(/\n/);
          return (
            <p key={idx} className="mb-3 last:mb-0 leading-relaxed">
              {lines.map((line, i) => (
                <React.Fragment key={i}>
                  {line}
                  {i < lines.length - 1 && <br />}
                </React.Fragment>
              ))}
            </p>
          );
        })}
      </div>
    );
  };

  return (
    <div
      className={`max-w-[85%] md:max-w-[70%] rounded-2xl px-4 py-3 animate-fadeIn ${
        message.role === 'user'
          ? 'ml-auto bg-indigo-600 text-white'
          : isDark
          ? 'bg-gray-700 text-gray-100'
          : 'bg-white text-gray-900 border border-gray-200'
      }`}
    >
      {renderText(message.content)}
    </div>
  );
};

export default KbChatBubble;

