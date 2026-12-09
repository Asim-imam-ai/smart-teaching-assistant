import type {Organization} from '../../../types';
import {Card,Badge,EmptyState} from '../../../components/ui';
export function OrganizationList({rows}:{rows:Organization[]}){return rows.length?<div className="space-y-3">{rows.map(o=><Card key={o.id} className="flex justify-between gap-3 items-center"><div><p className="font-bold">{o.name}</p><p className="text-xs text-slate-400">{o.id}</p></div><Badge tone="success">{o.status}</Badge></Card>)}</div>:<EmptyState title="No organizations" description="Create an organization to start managing teachers and courses."/>}
