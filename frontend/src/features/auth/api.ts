import {api,API_BASE,request} from '../../lib/api-client';
import {session,type AuthPayload} from '../../lib/auth';
import type {User} from '../../types';
let bootstrapPromise: Promise<AuthPayload|null>|null=null;
async function bootstrap(){
 const csrf=document.cookie.split('; ').find(c=>c.startsWith('sta_csrf='))?.split('=')[1];
 if(!csrf)return null;
 try{const result=await request<AuthPayload>('/auth/refresh',{method:'POST',headers:{'X-CSRF-Token':decodeURIComponent(csrf)}},false);session.update(result);return result}
 catch{session.clear();return null}
}
export const authApi={
 register:(data:{email:string;display_name:string;password:string})=>api.post<User>('/auth/register',data),
 login:async(data:{email:string;password:string})=>{const result=await api.post<AuthPayload>('/auth/login',data);session.update(result);return result},
 refresh:()=>{
  if(!bootstrapPromise)bootstrapPromise=bootstrap().finally(()=>{bootstrapPromise=null});
  return bootstrapPromise;
 },
 logout:async()=>{try{const csrf=session.csrf;await fetch(`${API_BASE}/auth/logout`,{method:'POST',credentials:'include',headers:{...(session.token?{Authorization:`Bearer ${session.token}`} :{}),...(csrf?{'X-CSRF-Token':csrf}:{})}})}finally{session.clear()}},
 me:()=>api.get<User>('/users/me'),
};
