import type {ReactNode} from 'react';
import {Card} from '../../../components/ui';
export function StatCard({label,value,icon}:{label:string;value:string|number;icon:ReactNode}){return <Card className="flex items-center gap-4"><div className="grid size-12 shrink-0 place-items-center rounded-xl bg-brand-50 text-brand-600">{icon}</div><div><p className="text-sm text-slate-500">{label}</p><p className="text-2xl font-extrabold text-ink mt-1">{value}</p></div></Card>}
