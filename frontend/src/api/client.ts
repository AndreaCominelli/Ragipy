import axios from 'axios';
import { handleError } from '../errors/errorHandler';

const protocol = process.env.REACT_APP_API_PROTOCOL || 'http';
const host = process.env.REACT_APP_API_HOST || 'localhost';
const port = process.env.REACT_APP_API_PORT || '8000';

export const API_BASE_URL = `${protocol}://${host}:${port}`;

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
});

// Ogni fallimento di rete o del server viene inoltrato all'handler centralizzato.
apiClient.interceptors.response.use(
  (response) => response,
  (error: unknown) => {
    handleError(error);
    return Promise.reject(error);
  },
);

export default apiClient;
