export type Message = {
  role: 'user' | 'assistant',
  content: string,
  timestamp: string,
  sources?: Source[]
};

export type Source = {
  file: string,
  page: int
};
