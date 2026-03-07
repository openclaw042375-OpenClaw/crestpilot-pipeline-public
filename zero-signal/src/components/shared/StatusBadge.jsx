import { Circle } from 'lucide-react';
import { STATUS_CLASSES } from '../../config/constants';

export default function StatusBadge({ status = 'idle', className = '' }) {
  const baseClass = `px-3 py-1 rounded-full text-xs font-medium flex items-center gap-1 ${STATUS_CLASSES[status] || STATUS_CLASSES.idle}`;
  return (
    <div className={`${baseClass} ${className}`}>
      <Circle className="w-2 h-2" />
      {status.toUpperCase()}
    </div>
  );
}
