import {useState} from 'react';
import {Outlet} from 'react-router-dom';
import {Sidebar} from './Sidebar';import {Navbar} from './Navbar';import {MobileNav} from './MobileNav';
export function AppShell(){const [open,setOpen]=useState(false);return <div className="min-h-screen bg-[#f8fafd] lg:grid lg:grid-cols-[252px_minmax(0,1fr)]"><div className="hidden lg:block sticky top-0 h-screen"><Sidebar/></div><div className="min-w-0"><Navbar onMenu={()=>setOpen(true)}/><main className="mx-auto max-w-[1440px] px-5 py-7 sm:px-8 sm:py-9"><Outlet/></main></div><MobileNav open={open} onClose={()=>setOpen(false)}/></div>}
