const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export interface SearchResult {
  p_id: number;
  name: string;
  price: number;
  colour: string;
  color?: string;
  brand: string;
  img: string;
  ratingCount: number | null;
  avg_rating: number | null;
  description: string;
  p_attributes: string;
}

export interface SearchResponse {
  success: string;
  data: SearchResult[];
}

export const uploadImage = async (file: File): Promise<SearchResult[]> => {
  try {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${API_BASE_URL}/search-agent/upload`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      throw new Error('Image upload failed');
    }

    const data = await response.json();
    const results: SearchResult[] = data.data || [];
    return results.map((item) => ({ ...item, color: item.colour }));
  } catch (error) {
    console.error('Image upload error:', error);
    throw error;
  }
};

export const searchProducts = async (
  query: string
): Promise<SearchResult[]> => {
  try {
    const response = await fetch(`${API_BASE_URL}/search-agent/query`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      } as HeadersInit,
      body: JSON.stringify({
        prompt: query,
        history: []
      }),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data: SearchResponse = await response.json();

    if (data.success !== 'true') {
      throw new Error('Search request was not successful');
    }

    return data.data.map((item) => ({ ...item, color: item.colour }));
  } catch (error) {
    console.error('Error searching products:', error);
    
    if (error instanceof Error) {
      throw new Error(`Failed to search products: ${error.message}`);
    }

    throw new Error('Failed to search products. Please try again.');
  }
};
