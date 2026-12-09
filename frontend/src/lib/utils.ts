import {clsx, type ClassValue} from 'clsx';
import {twMerge} from 'tailwind-merge';
export const cn=(...values:ClassValue[])=>twMerge(clsx(values));
export const formatDate=(value:string|undefined)=>value?new Intl.DateTimeFormat(undefined,{dateStyle:'medium'}).format(new Date(value)):'—';
export const shortId=(id:string)=>id.slice(0,8);
export const sentenceCase=(s:string)=>s.replaceAll('_',' ').replace(/\b\w/g,c=>c.toUpperCase());
