import { ChevronDown } from 'lucide-react';
import { useState } from 'react';
import { useModels } from '../../hooks/useModels';

export default function ModelDropdown({ value, onChange, className = '' }) {
  const models = useModels();
  const [open, setOpen] = useState(false);

  const selected = models.find(m => m === value) || models[0];

  return (
    <div className={`relative ${className}`}>
      <button
        onClick={() => setOpen(!open)}
        className="flex items-center gap-2 px-3 py-2 bg-zs-card border border-zs-border rounded-lg text-zs-text text-sm hover:bg-zs-sidebar"
      >
        <span className="truncate max-w-32">{selected?.split('/').pop()}</span>
        <ChevronDown className="w-4 h-4" />
      </button>
      {open && (
        <div className="absolute top-full left-0 mt-1 bg-zs-card border border-zs-border rounded-lg shadow-lg min-w-full z-50 max-h-48 overflow-auto">
          {models.map(model => (
            <button
              key={model}
              onClick={() => {
                onChange(model);
                setOpen(false);
              }}
              className="w-full text-left px-3 py-2 text-sm text-zs-text hover:bg-zs-sidebar first:rounded-t last:rounded-b truncate"
            >
              {model}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
