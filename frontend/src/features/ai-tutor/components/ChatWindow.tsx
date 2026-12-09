// import {useEffect,useRef} from 'react';
// import {Sparkles} from 'lucide-react';
// import type {Message} from '../api';
// import {ChatMessage} from './ChatMessage';
// import {Spinner} from '../../../components/ui';
// export function ChatWindow({messages,loading}:{messages:Message[];loading:boolean}){const end=useRef<HTMLDivElement>(null);useEffect(()=>end.current?.scrollIntoView({behavior:'smooth'}),[messages.length]);return <div className="flex-1 min-h-0 overflow-y-auto p-5 sm:p-7 space-y-5">{messages.length===0&&<div className="h-full flex flex-col items-center justify-center text-center"><span className="size-16 grid place-items-center rounded-2xl bg-brand-50 text-brand-600"><Sparkles size={29}/></span><h2 className="mt-5 text-xl font-extrabold text-ink">Ask anything about your lessons</h2><p className="muted mt-2 max-w-md">Your AI tutor can explain concepts, break down tough ideas, and help you study with confidence.</p></div>}{messages.map(m=><ChatMessage key={m.id} message={m}/>)}{loading&&<Spinner label="Tutor is thinking…"/>}<div ref={end}/></div>}





import { useEffect, useRef } from "react";
import { Sparkles } from "lucide-react";

import type { Message } from "../api";
import { ChatMessage } from "./ChatMessage";
import { Spinner } from "../../../components/ui";

interface ChatWindowProps {
    messages: Message[];
    loading: boolean;
}

export function ChatWindow({
    messages,
    loading,
}: ChatWindowProps) {
    const endRef = useRef<HTMLDivElement>(null);

    // Scroll to the latest message when the message count changes.
    useEffect(() => {
        endRef.current?.scrollIntoView({
            behavior: "smooth",
            block: "end",
        });
    }, [messages.length]);

    return (
        <div className="flex-1 min-h-0 overflow-y-auto p-5 sm:p-7 space-y-5">
            {/* Empty conversation state */}
            {messages.length === 0 && (
                <div className="h-full flex flex-col items-center justify-center text-center">
                    <span className="size-16 grid place-items-center rounded-2xl bg-brand-50 text-brand-600">
                        <Sparkles size={29} />
                    </span>

                    <h2 className="mt-5 text-xl font-extrabold text-ink">
                        Ask anything about your lessons
                    </h2>

                    <p className="muted mt-2 max-w-md">
                        Your AI tutor can explain concepts, break down tough ideas,
                        and help you study with confidence.
                    </p>
                </div>
            )}

            {/* Conversation messages */}
            {messages.map((message) => (
                <ChatMessage
                    key={message.id}
                    message={message}
                />
            ))}

            {/* AI response loading indicator */}
            {loading && (
                <Spinner label="Tutor is thinking…" />
            )}

            {/* Scroll target */}
            <div ref={endRef} />
        </div>
    );
}
