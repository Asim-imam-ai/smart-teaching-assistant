import React from 'react';
import {createRoot} from 'react-dom/client';
import App from './app/App';
import {Providers} from './app/providers';
import './styles/globals.css';
const root=document.getElementById('root');if(!root)throw new Error('Missing #root');
createRoot(root).render(<React.StrictMode><Providers><App/></Providers></React.StrictMode>);
