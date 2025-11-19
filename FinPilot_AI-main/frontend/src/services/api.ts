// src/services/api.ts
const API_URL = 'http://localhost:8000'; // Update if different in production

export const askQuestion = async (question: string) => {
  try {
    const response = await fetch(`${API_URL}/ask`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ query: question }),
    });
    return await response.json();
  } catch (error) {
    console.error('API Error:', error);
    return {
      success: false,
      error: 'Network error',
      message: null
    };
  }
};