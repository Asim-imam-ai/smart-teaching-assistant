import {useState,type FormEvent} from 'react';
import {Link,useNavigate,useLocation} from 'react-router-dom';
import {LogIn} from 'lucide-react';
import {AuthForm} from '../components/AuthForm';
import {useAuth} from '../hooks/useAuth';
import {Button,Input,ErrorNotice} from '../../../components/ui';
export default function LoginPage(){const {login}=useAuth();const navigate=useNavigate();const location=useLocation();const [email,setEmail]=useState('');const [password,setPassword]=useState('');const [pending,setPending]=useState(false);const [error,setError]=useState<unknown>(null);
 async function submit(e:FormEvent){e.preventDefault();setPending(true);setError(null);try{await login(email,password);const returnTo=(location.state as {from?:string}|null)?.from;navigate(returnTo?.startsWith('/')?returnTo:'/dashboard',{replace:true})}catch(err){setError(err)}finally{setPending(false)}}
 return <AuthForm title="Welcome back" description="Sign in to continue your learning journey."><form onSubmit={submit} className="space-y-5"><div><label className="label" htmlFor="email">Email address</label><Input id="email" type="email" autoComplete="username" required value={email} onChange={e=>setEmail(e.target.value)} placeholder="you@school.edu"/></div><div><label className="label" htmlFor="password">Password</label><Input id="password" type="password" autoComplete="current-password" required value={password} onChange={e=>setPassword(e.target.value)}/></div>{error&&<ErrorNotice error={error}/>}<Button type="submit" className="w-full" loading={pending}><LogIn className="size-4"/> Sign in</Button><p className="text-sm text-center text-slate-500">New here? <Link to="/register" className="font-bold text-brand-600 hover:underline">Create an account</Link></p></form></AuthForm>}
