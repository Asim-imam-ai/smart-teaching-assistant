import {X} from 'lucide-react';
import {Sidebar} from './Sidebar';
export function MobileNav({open,onClose}:{open:boolean;onClose:()=>void}){if(!open)return null;return <div className="fixed inset-0 z-50 lg:hidden"><button className="absolute inset-0 bg-slate-950/50 w-full h-full" aria-label="Close navigation" onClick={onClose}/><div className="relative h-full w-72 shadow-2xl"><Sidebar onNavigate={onClose}/><button onClick={onClose} aria-label="Close menu" className="absolute right-3 top-5 p-2"><X size={19}/></button></div></div>}
