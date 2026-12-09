import {useState,type ReactNode} from 'react';
import {Eye,EyeOff} from 'lucide-react';
import {Button} from '../../../components/ui';
export function AnswerReveal({children}:{children:ReactNode}){const [show,setShow]=useState(false);return <div><Button type="button" variant="outline" onClick={()=>setShow(v=>!v)}>{show?<EyeOff size={16}/>:<Eye size={16}/>} {show?'Hide model answer':'Reveal model answer'}</Button>{show&&<div className="mt-3 border-l-4 border-indigo-300 bg-indigo-50 rounded-r-xl p-4 text-sm text-slate-700 whitespace-pre-wrap">{children}</div>}</div>}
