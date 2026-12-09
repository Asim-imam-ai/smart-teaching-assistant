import {FileText} from 'lucide-react';
import type {Source} from '../api';
export function SourceCitation({sources}:{sources:Source[]}){if(!sources.length)return null;return <div className="mt-3 flex flex-wrap gap-2">{sources.map((s,i)=><span key={`${s.chunk_id??i}`} className="inline-flex gap-1 items-center text-xs text-slate-500 bg-white/70 rounded-lg border border-slate-200 px-2 py-1"><FileText size={13}/>{s.filename??'Course material'}{s.page_number!=null?` · p. ${s.page_number}`:''}</span>)}</div>}
