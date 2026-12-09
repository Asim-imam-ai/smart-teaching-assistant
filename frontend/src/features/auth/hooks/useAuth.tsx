import {createContext,useCallback,useContext,useEffect,useState,type ReactNode} from 'react';
import {authApi} from '../api';
import {session} from '../../../lib/auth';
import {useQueryClient} from '@tanstack/react-query';
import type {User} from '../../../types';
type AuthContextValue={user:User|null;loading:boolean;login:(email:string,password:string)=>Promise<void>;register:(values:{display_name:string;email:string;password:string})=>Promise<void>;logout:()=>Promise<void>};
const Context=createContext<AuthContextValue|null>(null);
export function AuthProvider({children}:{children:ReactNode}){
 const queryClient=useQueryClient();
 const [user,setUser]=useState<User|null>(session.user);const [loading,setLoading]=useState(true);
 useEffect(()=>{let active=true;authApi.refresh().then(result=>{if(active){setUser(result?.user??null);setLoading(false)}}).catch(()=>{if(active)setLoading(false)});return()=>{active=false}},[]);
 const login=useCallback(async(email:string,password:string)=>{queryClient.clear();const result=await authApi.login({email,password});setUser(result.user)},[queryClient]);
 const register=useCallback(async(values:{display_name:string;email:string;password:string})=>{await authApi.register(values);await login(values.email,values.password)},[login]);
 const logout=useCallback(async()=>{try{await authApi.logout()}finally{queryClient.clear();setUser(null)}},[queryClient]);
 useEffect(()=>{const lost=()=>{session.clear();queryClient.clear();setUser(null)};window.addEventListener('sta:unauthorized',lost);return()=>window.removeEventListener('sta:unauthorized',lost)},[queryClient]);
 return <Context.Provider value={{user,loading,login,register,logout}}>{children}</Context.Provider>;
}
export function useAuth(){const context=useContext(Context);if(!context)throw new Error('AuthProvider missing');return context}
