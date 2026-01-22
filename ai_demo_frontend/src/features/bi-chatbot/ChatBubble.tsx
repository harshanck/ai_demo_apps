import React, { useEffect, useMemo, useRef } from 'react';
import { useTheme } from '../../contexts/ThemeContext';
import { ResponseData } from '../../services/chatService';

export interface Message {
  id: string;
  text: string;
  sender: 'user' | 'bot';
  timestamp: Date;
  responseData?: ResponseData;
}

interface ChatBubbleProps {
  message: Message;
}

const ChartBubble: React.FC<{ html: string; id: string; theme: 'light' | 'dark' | 'system' }> = ({ html, id, theme }) => {
  const iframeRef = useRef<HTMLIFrameElement>(null);

  const htmlWithResizeScript = useMemo(() => {
    const injected = `
    <script src="https://cdn.tailwindcss.com"></script>
    <script>tailwind.config={darkMode:'class'}</script>
    <style>
      html,body{margin:0;padding:0}
      body{overflow:hidden}
      #chart-container{width:100%;height:100%}
    </style>
    <script>
      (function(){
        function applyTheme(){
          var docEl=document.documentElement;
          var t='${theme}';
          if(t==='system'){
            var m=window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches;
            docEl.classList.toggle('dark',!!m);
          }else{
            docEl.classList.toggle('dark',t==='dark');
          }
        }
        applyTheme();
        if(window.matchMedia){
          var mq=window.matchMedia('(prefers-color-scheme: dark)');
          if(mq.addEventListener){mq.addEventListener('change',applyTheme);}
          else if(mq.addListener){mq.addListener(applyTheme);}
        }
        var tmo;
        function getHeight(){
          var b=document.body,d=document.documentElement;
          return Math.max(b?b.scrollHeight:0,d?d.scrollHeight:0,b?b.offsetHeight:0,d?d.offsetHeight:0,b?b.clientHeight:0,d?d.clientHeight:0);
        }
        function post(){
          window.parent.postMessage({type:'chartHeightUpdate',iframeId:'${id}',height:getHeight()},'*');
        }
        function debounce(){clearTimeout(tmo);tmo=setTimeout(post,80);}
        if(!window._cb_resize_bound_){
          window._cb_resize_bound_=true;
          window.addEventListener('load',post,{once:true});
          window.addEventListener('resize',debounce);
          var ro='ResizeObserver'in window?new ResizeObserver(debounce):null;
          if(ro)ro.observe(document.documentElement);
          var mo=new MutationObserver(debounce);
          mo.observe(document.documentElement,{childList:true,subtree:true,attributes:true,characterData:true});
          setTimeout(post,100);
          setTimeout(post,400);
          setTimeout(post,800);
        }
      })();
    </script>
    `;
    const themingShellStart = `<div class="min-h-full bg-white text-gray-900 dark:bg-gray-900 dark:text-gray-100">`;
    const themingShellEnd = `</div>`;
    let doc = html;
    if (doc.includes('</head>')) {
      doc = doc.replace('</head>', injected + '</head>');
    } else if (doc.includes('<body')) {
      doc = doc.replace(/<body[^>]*>/i, (m) => m + injected);
    } else {
      doc = injected + doc;
    }
    if (/<body[^>]*>/.test(doc) && doc.includes('</body>')) {
      doc = doc.replace(/<body[^>]*>/i, (m) => m + themingShellStart).replace('</body>', themingShellEnd + '</body>');
    } else {
      doc = themingShellStart + doc + themingShellEnd;
    }
    return doc;
  }, [html, id, theme]);

  useEffect(() => {
    const handleResizeMessage = (event: MessageEvent) => {
      if (event?.data?.type !== 'chartHeightUpdate') return;
      if (event.data.iframeId !== id) return;
      if (!iframeRef.current) return;
      const h = Number(event.data.height);
      if (!Number.isFinite(h) || h <= 0) return;
      iframeRef.current.style.height = `${h}px`;
      if (!iframeRef.current.classList.contains('loaded')) {
        iframeRef.current.classList.add('loaded');
      }
    };
    window.addEventListener('message', handleResizeMessage);
    return () => window.removeEventListener('message', handleResizeMessage);
  }, [id]);

  return (
    <div className="w-full mt-1 transition-[height] duration-200 ease-out">
      <iframe
        ref={iframeRef}
        id={id}
        title="Chart/Table Preview"
        sandbox="allow-scripts allow-same-origin"
        srcDoc={htmlWithResizeScript}
        className="w-full border-0 block min-h-[200px] bg-transparent opacity-0 transition-opacity duration-300 ease-in-out"
        style={{ visibility: 'visible' }}
        onLoad={(e) => {
          const iframe = e.target as HTMLIFrameElement;
          iframe.classList.add('opacity-100');
        }}
      />
    </div>
  );
};

const ChatBubble: React.FC<ChatBubbleProps> = ({ message }) => {
  const { theme } = useTheme();
  const isUser = message.sender === 'user';
  const messageId = `msg-${message.id}`;

  return (
    <div className={`flex w-full ${isUser ? 'justify-end' : 'justify-start'} mb-4 animate-fadeIn`}>
      <div className={`flex items-end w-full max-w-[90%] sm:max-w-[80%] ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
        <div
          className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
            isUser
              ? 'bg-blue-500 text-white ml-2'
              : 'bg-gray-300 text-gray-700 dark:bg-gray-600 dark:text-gray-100 mr-2'
          }`}
        >
          {isUser ? (
            <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20" xmlns="http://www.w3.org/2000/svg">
              <path fillRule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clipRule="evenodd" />
            </svg>
          ) : (
            <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20" xmlns="http://www.w3.org/2000/svg">
              <path
                fillRule="evenodd"
                d="M18 10c0 3.866-3.582 7-8 7a8.841 8.841 0 01-4.083-.98L2 17l1.338-3.123C2.493 12.767 2 11.434 2 10c0-3.866 3.582-7 8-7s8 3.134 8 7zM7 9H5v2h2V9zm8 0h-2v2h2V9zM9 9h2v2H9V9z"
                clipRule="evenodd"
              />
            </svg>
          )}
        </div>

        <div className={`flex flex-col ${message.sender === 'user' ? 'items-end' : 'items-start'} mb-4`}>
          <div
            className={`max-w-3xl rounded-lg px-4 py-2 ${
              message.sender === 'user'
                ? 'bg-blue-500 text-white'
                : 'bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200'
            }`}
          >
            <div className="whitespace-pre-wrap">{message.text}</div>
            {message.responseData?.html && (
              <div className="mt-2 w-full">
                {message.responseData.html ? (
                  <ChartBubble html={message.responseData.html} id={messageId} theme={theme as any} />
                ) : (
                  <div className="text-red-500">No HTML content available</div>
                )}
              </div>
            )}
          </div>
          <div
            className={`text-xs mt-1 ${
              message.sender === 'user' ? 'text-blue-100' : 'text-gray-500 dark:text-gray-400'
            }`}
          >
            {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatBubble;
