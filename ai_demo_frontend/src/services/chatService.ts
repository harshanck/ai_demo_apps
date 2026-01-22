const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export interface HistoryItem {
  role: 'user' | 'assistant';
  content: string;
}

export interface ResponseData {
  memory: string;
  data: string;
  html?: string;
  message: string;
  outputType: 'TEXT' | 'CHART' | 'TABLE';
}

export interface ChatApiResponse {
  success: string;
  data: {
    response: ResponseData;
  };
  history?: HistoryItem[];
}

export interface ChatRequest {
  prompt: string;
  history: Array<{ role: 'user' | 'assistant'; content: string }>;
}

export const sendMessage = async (
  prompt: string,
  history: Array<{ role: 'user' | 'assistant'; content: string }> = []
): Promise<{ responseData: ResponseData; history: Array<{ role: 'user' | 'assistant'; content: string }> }> => {
  try {
    const response = await fetch(`${API_BASE_URL}/bi-chat-bot/ask`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      } as HeadersInit,
      body: JSON.stringify({
        prompt,
        history: history.map(({ role, content }) => ({ role, content }))
      } as ChatRequest),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data: ChatApiResponse = await response.json();

    if (data.success !== 'true') {
      throw new Error('API returned unsuccessful response');
    }

    const historyItems = ((data as any)?.history ?? data.data.history) || [];
    const assistantResponse = historyItems.find((item: any) => item.role === 'assistant');
    let assistantContent = '';
    
    if (assistantResponse) {
      if (Array.isArray(assistantResponse.content)) {
        const contentItem = assistantResponse.content[0];
        if (contentItem && typeof contentItem === 'object' && 'text' in contentItem) {
          assistantContent = contentItem.text;
        }
      } else if (typeof assistantResponse.content === 'string') {
        assistantContent = assistantResponse.content;
      }
    }

    const updatedHistory: Array<{ role: 'user' | 'assistant'; content: string }> = [
      ...history,
      { role: 'user' as const, content: prompt },
      { role: 'assistant' as const, content: assistantContent }
    ];

    return {
      responseData: data.data.response,
      history: updatedHistory
    };
  } catch (error) {
    console.error('Error sending message:', error);

    if (error instanceof Error) {
      throw new Error(`Failed to send message: ${error.message}`);
    }

    throw new Error('Failed to send message. Please try again.');
  }
};

export const checkApiHealth = async (): Promise<boolean> => {
  try {
    const response = await fetch(`${API_BASE_URL}/health`, {
      method: 'GET',
    });
    return response.ok;
  } catch (error) {
    console.error('API health check failed:', error);
    return false;
  }
};
