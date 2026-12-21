import { ChangeEvent, DragEvent, useState } from 'react';
import Logo from './Logo';
import {
  FileIcon, PanelIcon, UploadIcon,
} from './icons';

interface SidebarProps {
  open: boolean;
  onToggle: () => void;
  documents: string[];
  isLoading: boolean;
  isUploading: boolean;
  onUpload: (file: File) => void;
}

const Sidebar = ({
  open, onToggle, documents, isLoading, isUploading, onUpload,
}: SidebarProps) => {
  const [isDragging, setIsDragging] = useState(false);

  const handleFiles = (files: FileList | null) => {
    if (!files) return;
    Array.from(files).forEach((file) => onUpload(file));
  };

  const handleDrop = (event: DragEvent<HTMLElement>) => {
    event.preventDefault();
    setIsDragging(false);
    handleFiles(event.dataTransfer.files);
  };

  const handleDragOver = (event: DragEvent<HTMLElement>) => {
    event.preventDefault();
    setIsDragging(true);
  };

  const handleChange = (event: ChangeEvent<HTMLInputElement>) => {
    handleFiles(event.target.files);
    // Permette di ricaricare lo stesso file più volte
    // eslint-disable-next-line no-param-reassign
    event.target.value = '';
  };

  return (
    <aside
      onDrop={handleDrop}
      onDragOver={handleDragOver}
      onDragLeave={() => setIsDragging(false)}
      className={`relative flex shrink-0 flex-col overflow-hidden border-r border-light/10 bg-[#181818] transition-[width] duration-300 ease-out ${
        open ? 'w-72' : 'w-16'
      }`}
    >
      {/* Header: nome dell'applicativo a sinistra + toggle della sidebar */}
      <header className="flex h-16 shrink-0 items-center justify-between px-4">
        <Logo className={`transition-opacity duration-200 ${open ? 'opacity-100' : 'pointer-events-none w-0 opacity-0'}`} />
        <button
          type="button"
          onClick={onToggle}
          className="p-1.5 text-light/60 transition-colors hover:bg-light/10 hover:text-light"
          aria-label={open ? 'Chiudi barra laterale' : 'Apri barra laterale'}
          aria-expanded={open}
        >
          <PanelIcon />
        </button>
      </header>

      <div className="px-2">
        <label
          htmlFor="file-upload"
          className={`group flex cursor-pointer items-center gap-3 px-3 py-2.5 font-medium transition-colors ${
            isUploading ? 'cursor-wait text-light/50' : 'text-light hover:bg-light/10'
          }`}
          title="Carica PDF"
        >
          <span className="flex h-5 w-5 shrink-0 items-center justify-center text-primary">
            <UploadIcon />
          </span>
          <span className={`whitespace-nowrap transition-opacity ${open ? 'opacity-100' : 'opacity-0'}`}>
            {isUploading ? 'Caricamento…' : 'Carica PDF'}
          </span>
          <input
            id="file-upload"
            type="file"
            accept="application/pdf,.pdf"
            multiple
            className="sr-only"
            onChange={handleChange}
            disabled={isUploading}
          />
        </label>
      </div>

      <div className={`flex min-h-0 flex-1 flex-col transition-opacity duration-200 ${open ? 'opacity-100' : 'pointer-events-none opacity-0'}`}>
        <div className="flex items-center justify-between px-5 pb-2 pt-6">
          <h2 className="text-xs font-semibold uppercase tracking-[0.18em] text-light/40">Documenti</h2>
          <span className="bg-light/10 px-1.5 py-0.5 font-pixel text-[10px] text-light/60">
            {documents.length}
          </span>
        </div>

        <ul className="scrollbar-thin flex-1 overflow-y-auto px-2" aria-label="Documenti caricati">
          {isLoading && <li className="px-3 py-2 text-sm text-light/40">Caricamento…</li>}
          {!isLoading && documents.length === 0 && (
            <li className="px-3 py-2 text-sm text-light/40">Nessun documento caricato.</li>
          )}
          {documents.map((name) => (
            <li
              key={name}
              title={name}
              className="flex animate-fade-up items-center gap-3 border-l-2 border-transparent px-3 py-2 text-sm text-light/80 transition-colors hover:border-primary hover:bg-light/5 hover:text-light"
            >
              <FileIcon className="h-4 w-4 shrink-0 text-light/40" />
              <span className="truncate">{name}</span>
            </li>
          ))}
        </ul>

        <p className="border-t border-light/10 px-5 py-4 text-xs leading-relaxed text-light/40">
          Trascina un PDF in questa colonna per aggiungerlo alla knowledge base.
        </p>
      </div>

      {isDragging && (
        <div className="pointer-events-none absolute inset-2 flex items-center justify-center border-2 border-dashed border-primary bg-secondary/90">
          <span className="px-4 text-center text-sm font-medium text-primary">Rilascia il PDF</span>
        </div>
      )}
    </aside>
  );
};

export default Sidebar;
