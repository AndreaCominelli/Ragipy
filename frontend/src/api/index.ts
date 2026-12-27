import apiClient from './client';
import { handleError } from '../errors/errorHandler';
import type { Source } from '../components/types';

export interface QueryRequest {
  query: string;
}

export interface QueryResponse {
  message: string;
  sources: Source[];
}

export interface UploadResponse {
  fileName: string;
}

export interface ListResponse {
  fileNames: string[];
}

export class ValidationError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'ValidationError';
  }
}

const PDF_MIME_TYPE = 'application/pdf';

export const isPdfFile = (file: File): boolean => (
  file.type === PDF_MIME_TYPE && file.name.toLowerCase().endsWith('.pdf')
);

/** POST /query: inoltra la domanda dell'utente al modello. */
export const sendQuery = async (query: string): Promise<QueryResponse> => {
  const body: QueryRequest = { query };
  const { data } = await apiClient.post<QueryResponse>('/query', body);
  return data;
};

/** POST /upload: carica un PDF nella knowledge base dopo averne validato il tipo. */
export const uploadFile = async (file: File): Promise<UploadResponse> => {
  if (!isPdfFile(file)) {
    const error = new ValidationError(`"${file.name}" non è un PDF. È possibile caricare solo file PDF.`);
    handleError(error);
    throw error;
  }
  const formData = new FormData();
  formData.append('file', file);
  const { data } = await apiClient.post<UploadResponse>('/upload', formData);
  return data;
};

/** GET /list: restituisce i nomi dei file presenti nella knowledge base. */
export const listFiles = async (): Promise<string[]> => {
  const { data } = await apiClient.get<ListResponse>('/list');
  return data.fileNames ?? [];
};
