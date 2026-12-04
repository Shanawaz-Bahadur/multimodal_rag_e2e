import { CheckCircle2, CircleDashed, Clock3, XCircle } from 'lucide-react';
import type { DocumentStatus } from '../types';

const statusConfig: Record<DocumentStatus, { label: string; className: string; icon: typeof CheckCircle2 }> = {
  COMPLETED: { label: 'Ready', className: 'status-ready', icon: CheckCircle2 },
  PROCESSING: { label: 'Processing', className: 'status-processing', icon: CircleDashed },
  UPLOADED: { label: 'Queued', className: 'status-uploaded', icon: Clock3 },
  FAILED: { label: 'Failed', className: 'status-failed', icon: XCircle },
};

export function StatusBadge({ status }: { status: DocumentStatus }) {
  const config = statusConfig[status];
  const Icon = config.icon;
  return (
    <span className={`status-badge ${config.className}`}>
      <Icon size={13} />
      {config.label}
    </span>
  );
}
