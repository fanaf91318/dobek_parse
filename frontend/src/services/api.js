const BASE_URL = 'http://167.99.241.200:8054/data';

/**
 * Fetch data from the specified source.
 * @param {string} source - 'soliq_uz_data' or 'norma_uz_data'
 * @param {number} page - Page number (1-based)
 * @param {number} limit - Items per page
 * @returns {Promise<Object>} Response data
 */
export const fetchData = async (source, page = 1, limit = 20) => {
  try {
    const response = await fetch(`${BASE_URL}/${source}?page=${page}&limit=${limit}`, {
      headers: {
        'accept': 'application/json'
      }
    });

    if (!response.ok) {
      throw new Error(`API Error: ${response.statusText}`);
    }

    const result = await response.json();
    return result;
  } catch (error) {
    console.error("Failed to fetch data:", error);
    throw error;
  }
};
