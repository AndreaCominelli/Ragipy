import { useCallback, useEffect, useState } from 'react';
import { listFiles, sendQuery, uploadFile } from './api';
import ModelResponse from './components/ModelResponse';
import QueryForm from './components/QueryForm';
import Sidebar from './components/Sidebar';
import ErrorBanner from './errors/ErrorBanner';

const App = () => {
  const [documents, setDocuments] = useState<string[]>([]);
  const [isLoadingDocuments, setIsLoadingDocuments] = useState(true);
  const [isUploading, setIsUploading] = useState(false);
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [isAsking, setIsAsking] = useState(false);
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);

  const refreshDocuments = useCallback(async () => {
    setIsLoadingDocuments(true);
    try {
      setDocuments(await listFiles());
    } catch {
      // Errore già notificato all'handler centralizzato dal modulo API
    } finally {
      setIsLoadingDocuments(false);
    }
  }, []);

  useEffect(() => {
    refreshDocuments();
  }, [refreshDocuments]);

  const handleUpload = async (file: File) => {
    setIsUploading(true);
    try {
      await uploadFile(file);
      await refreshDocuments();
    } catch {
      // Errore già notificato all'handler centralizzato dal modulo API
    } finally {
      setIsUploading(false);
    }
  };

  const handleAsk = async (query: string) => {
    setQuestion(query);
    setAnswer('');
    setIsAsking(true);
    try {
      const { message } = await sendQuery(query);
      setAnswer(message);
    } catch {
      setAnswer('Non è stato possibile ottenere una risposta.');
    } finally {
      setIsAsking(false);
    }
  };

  const hasAsked = question !== '';

  return (
    <div className="flex h-full">
      <Sidebar
        open={isSidebarOpen}
        onToggle={() => setIsSidebarOpen((open) => !open)}
        documents={documents}
        isLoading={isLoadingDocuments}
        isUploading={isUploading}
        onUpload={handleUpload}
      />
      <main className="main-glow relative min-w-0 flex-1 overflow-hidden">
        <div className="scrollbar-thin h-full overflow-y-auto">
          {hasAsked && <ModelResponse question={question} answer={answer} isLoading={isAsking} />}
        </div>
        {/* Sfumatura che separa la risposta dal form agganciato in basso */}
        <div
          className={`pointer-events-none absolute inset-x-0 bottom-0 h-40 bg-gradient-to-t from-secondary to-transparent transition-opacity duration-700 ${
            hasAsked ? 'opacity-100' : 'opacity-0'
          }`}
        />
        <QueryForm docked={hasAsked} disabled={isAsking} onSubmit={handleAsk} />
      </main>
      <ErrorBanner />
    </div>
  );
};

export default App;
