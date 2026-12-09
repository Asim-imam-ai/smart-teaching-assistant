import {session, type AuthPayload} from './auth';
export const API_BASE=import.meta.env.VITE_API_BASE_URL ?? '/api/v1';
const csrfFromCookie=()=>document.cookie.split('; ').find(x=>x.startsWith('sta_csrf='))?.split('=')[1];
export class ApiError extends Error {constructor(public status:number, public code:string, message:string){super(message);this.name='ApiError'}}
let refreshPromise:Promise<boolean>|null=null;
async function refreshSession(){
 const csrf=session.csrf??csrfFromCookie();
 if(!csrf) return false;
 if(!refreshPromise) refreshPromise=(async()=>{
  try{
   const res=await fetch(`${API_BASE}/auth/refresh`,{method:'POST',credentials:'include',headers:{'X-CSRF-Token':csrf}});
   if(!res.ok){session.clear();return false}
   session.update(await res.json() as AuthPayload);return true;
  }catch{session.clear();return false}
 })().finally(()=>{refreshPromise=null});
 return refreshPromise;
}
function parseMessage(payload:unknown):{code:string;message:string}{
 if(typeof payload!=='object'||payload===null)return {code:'unknown',message:'Request failed'};
 const obj=payload as Record<string,unknown>;
 const detail=obj.detail;
 if(typeof detail==='string')return{code:'error',message:detail};
 if(typeof detail==='object'&&detail!==null){const d=detail as Record<string,unknown>;return{code:String(d.code??'error'),message:String(d.message??'Request failed')}};
 if(Array.isArray(detail))return{code:'validation',message:detail.map(item=>(item as {msg?:string}).msg??'Invalid field').join('; ')};
 const nested=obj.error; if(nested && typeof nested==='object'){const e=nested as Record<string,unknown>;const details=Array.isArray(e.details)?e.details.map(item=>(item as {msg?:string}).msg??'Invalid field').join('; '):null;return {code:String(e.code??'request_failed'),message:String(e.message??details??'Request failed')}}
 return {code:String(obj.code??'request_failed'),message:String(obj.message??'Request failed')};
}
export async function request<T>(path:string,options:RequestInit={},allowRefresh=true):Promise<T>{
 const headers=new Headers(options.headers);
 if(session.token)headers.set('Authorization',`Bearer ${session.token}`);
 if(options.body && !(options.body instanceof FormData) && !headers.has('Content-Type'))headers.set('Content-Type','application/json');
 const response=await fetch(`${API_BASE}${path}`,{...options,headers,credentials:'include'});
 if(response.status===401 && allowRefresh && !path.startsWith('/auth/')){
  if(await refreshSession())return request<T>(path,options,false);
  window.dispatchEvent(new Event('sta:unauthorized'));
 }
 if(!response.ok){let payload:unknown=null;try{payload=await response.json()}catch{ /* non-JSON error */ }
  const error=parseMessage(payload);throw new ApiError(response.status,error.code,error.message);
 }
 if(response.status===204)return undefined as T;
 return response.json() as Promise<T>;
}
export const api={
 get:<T>(url:string)=>request<T>(url),
 post:<T>(url:string,body:unknown)=>request<T>(url,{method:'POST',body:JSON.stringify(body)}),
 put:<T>(url:string,body:unknown)=>request<T>(url,{method:'PUT',body:JSON.stringify(body)}),
 del:<T>(url:string)=>request<T>(url,{method:'DELETE'}),
 upload:<T>(url:string,form:FormData)=>request<T>(url,{method:'POST',body:form}),
};
