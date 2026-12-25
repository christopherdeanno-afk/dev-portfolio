import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { CheckCircle2, CircleDashed, RefreshCw, XCircle } from 'lucide-react';
import { api } from '@/lib/api';
import { Spinner } from '@/components/ui';

/** Settings → System Tools: detected external programs, versions, capabilities, install hints. */
export function ToolsSection() {
  const { data, isLoading } = useQuery({ queryKey: ['tools'], queryFn: api.tools });
  const qc = useQueryClient();
  const rescan = useMutation({ mutationFn: api.rescanTools, onSuccess: () => void qc.invalidateQueries({ queryKey: ['tools'] }) });
  if (isLoading || !data) return <Spinner />;
  return (
    <div className="space-y-3">
      <p className="text-sm text-text-muted">Inkwell uses programs already on your system for import and publishing. Missing ones only disable the features that need them — writing and the AI never depend on them.</p>
      <div className="overflow-hidden rounded-md border border-border">
        <table className="w-full text-sm">
          <thead className="bg-surface-2 text-left text-xs text-text-muted">
            <tr>
              <th className="px-3 py-1.5">Program</th>
              <th className="px-3 py-1.5">Status</th>
              <th className="px-3 py-1.5">Enables</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {data.tools.map((t) => (
              <tr key={t.id}>
                <td className="px-3 py-2">
                  <div className="font-medium">{t.label}</div>
                  {t.detected && <div className="font-mono text-[11px] text-text-faint">{t.detected.path}</div>}
                </td>
                <td className="px-3 py-2">
                  {t.detected?.ok ? (
                    <span className="flex items-center gap-1.5 text-success">
                      <CheckCircle2 size={14} /> {t.detected.version}
                    </span>
                  ) : t.detected ? (
                    <span className="flex items-center gap-1.5 text-warning" title={t.detected.note}>
                      <CircleDashed size={14} /> {t.detected.version} — {t.detected.note}
                    </span>
                  ) : (
                    <span className="flex flex-col gap-0.5 text-text-muted">
                      <span className="flex items-center gap-1.5">
                        <XCircle size={14} /> not found
                      </span>
                      <code className="font-mono text-[11px] text-text-faint">{t.installHint}</code>
                    </span>
                  )}
                </td>
                <td className="px-3 py-2 text-xs text-text-muted">{(t.detected?.capabilities ?? capabilitiesHint(t.id)).join(', ')}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="flex items-center gap-2 text-xs text-text-faint">
        <span>Last checked {new Date(data.tools[0]?.checkedAt ?? Date.now()).toLocaleTimeString()}</span>
        <button className="btn-ghost ml-auto" onClick={() => rescan.mutate()} disabled={rescan.isPending}>
          <RefreshCw size={13} /> Rescan
        </button>
      </div>
    </div>
  );
}

function capabilitiesHint(id: string): string[] {
  const m: Record<string, string[]> = {
    pandoc: ['DOCX/ODT/HTML/EPUB export', 'DOCX/ODT/EPUB import'],
    xelatex: ['PDF typesetting'],
    lualatex: ['PDF typesetting'],
    libreoffice: ['PDF fallback', 'DOC import'],
    calibre: ['Kindle MOBI/AZW3'],
    epubcheck: ['EPUB validation'],
    pdftotext: ['PDF import (text extraction)'],
    imagemagick: ['cover/image processing'],
  };
  return m[id] ?? [];
}
