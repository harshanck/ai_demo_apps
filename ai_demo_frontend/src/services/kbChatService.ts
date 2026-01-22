const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export const uploadPdf = async (file: File): Promise<void> => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE_URL}/kb-chat-bot/upload`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const errText = await response.text().catch(() => '');
    throw new Error(errText || `Upload failed with status ${response.status}`);
  }
};

export const askKbQuestion = async (prompt: string): Promise<string> => {
  const response = await fetch(`${API_BASE_URL}/kb-chat-bot/query`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    } as HeadersInit,
    body: JSON.stringify({ prompt, history: [] }),
  });

  if (!response.ok) {
    const errText = await response.text().catch(() => '');
    throw new Error(errText || `Query failed with status ${response.status}`);
  }

  // Try to robustly extract a string answer from varying API shapes
  try {
    const data = await response.json();
    // Prefer `data.answer` if present as per API sample
    const candidate =
      data?.data?.answer ??
      data?.data?.response?.message ??
      data?.data?.response?.data ??
      data?.data?.message ??
      data?.message ??
      null;
    if (typeof candidate === 'string') return candidate;
    return JSON.stringify(data);
  } catch {
    // Fallback to text
    return await response.text();
  }
};
