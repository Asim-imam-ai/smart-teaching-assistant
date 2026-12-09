import {API_BASE} from './api-client';
import {session} from './auth';
/** Phase 3 SSE endpoint replays saved messages; it does not emit tokens from an active LLM call. */
export async function replayConversation(id:string,onMessage:(event:{id:string;role:string;content:string;sources:unknown[]})=>void,signal?:AbortSignal){
 const res=await fetch(`${API_BASE}/chat/conversations/${encodeURIComponent(id)}/stream`,{
  headers:session.token?{Authorization:`Bearer ${session.token}`}:{},credentials:'include',signal,
 });
 if(!res.ok||!res.body)throw new Error('Conversation stream unavailable');
 const reader=res.body.getReader();const decoder=new TextDecoder();let buffer='';
 while(true){const {done,value}=await reader.read();if(done)break;buffer+=decoder.decode(value,{stream:true});
  const chunks=buffer.split('\n\n');buffer=chunks.pop()??'';
  for(const chunk of chunks){const type=chunk.split('\n').find(line=>line.startsWith('event:'))?.slice(6).trim();
   const data=chunk.split('\n').filter(line=>line.startsWith('data:')).map(line=>line.slice(5).trim()).join('\n');
   if(type==='message'&&data)onMessage(JSON.parse(data));}
 }
}
