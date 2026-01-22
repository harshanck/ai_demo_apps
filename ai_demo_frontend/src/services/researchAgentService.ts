const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export type ResearchStreamCallbacks = {
  onStatus: (message: string) => void;
  onReport: (report: string) => void;
  onError: (message: string) => void;
  onComplete?: () => void;
};

export const streamResearchReport = async (
  prompt: string,
  callbacks: ResearchStreamCallbacks,
  signal?: AbortSignal
): Promise<void> => {
  if (!prompt.trim()) {
    throw new Error('Prompt is required');
  }

  try {
    const response = await fetch(`${API_BASE_URL}/research-bot/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Accept: 'text/event-stream',
      } as HeadersInit,
      body: JSON.stringify({ prompt }),
      signal,
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const reader = response.body?.getReader();
    if (!reader) {
      throw new Error('Server did not return a readable stream');
    }

    const decoder = new TextDecoder();
    let buffer = '';

    const parseEventBlock = (block: string) => {
      const lines = block.split('\n');
      let eventType = '';
      const dataLines: string[] = [];

      for (const line of lines) {
        const trimmed = line.trim();
        if (!trimmed) continue;
        if (trimmed.startsWith('event:')) {
          eventType = trimmed.slice(6).trim();
        } else if (trimmed.startsWith('data:')) {
          dataLines.push(trimmed.slice(5).trim());
        }
      }

      if (!dataLines.length) return;

      const rawData = dataLines.join('\n');

      try {
        const parsed = JSON.parse(rawData);
        if ((eventType === 'status' || eventType === 'message') && parsed.message) {
          callbacks.onStatus(parsed.message);
        } else if (eventType === 'report' && typeof parsed.report === 'string') {
          callbacks.onReport(parsed.report);
        } else if (!eventType && parsed.message) {
          callbacks.onStatus(parsed.message);
        }
      } catch (error) {
        if (eventType === 'status') {
          callbacks.onStatus(rawData);
        }
      }
    };

    const flushBuffer = () => {
      let normalized = buffer.replace(/\r\n/g, '\n');
      while (true) {
        const delimiterIndex = normalized.indexOf('\n\n');
        if (delimiterIndex === -1) break;
        const block = normalized.substring(0, delimiterIndex);
        normalized = normalized.substring(delimiterIndex + 2);
        parseEventBlock(block);
      }
      buffer = normalized;
    };

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      if (value) {
        buffer += decoder.decode(value, { stream: true });
        flushBuffer();
      }
    }

    if (buffer.trim()) {
      parseEventBlock(buffer);
    }

    callbacks.onComplete?.();
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      return;
    }

    const errorMessage = error instanceof Error ? error.message : 'Research stream failed';
    callbacks.onError(errorMessage);
    throw error;
  }
};
