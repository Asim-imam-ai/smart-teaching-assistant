import {Navigate,Outlet,useLocation} from 'react-router-dom';
import {useAuth} from '../../features/auth/hooks/useAuth';
import {Spinner} from '../ui';
import {useMemberships} from '../../features/courses/hooks/useCourses';
export function RequireAuth(){const {user,loading}=useAuth();const location=useLocation();if(loading)return <div className="min-h-screen grid place-items-center"><Spinner label="Checking session…"/></div>;if(!user)return <Navigate to="/login" state={{from:location.pathname}} replace/>;return <Outlet/>}
export function RequirePlatformAdmin(){const {user}=useAuth();return user?.platform_role==='admin'?<Outlet/>:<Navigate to="/dashboard" replace/>}

export function RequireTeacher(){const {data:memberships=[],isLoading}=useMemberships();if(isLoading)return <Spinner/>;return memberships.some(m=>m.role==='teacher'||m.role==='admin')?<Outlet/>:<Navigate to="/dashboard" replace/>}
