import React, { useEffect, useState, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, Loader, Bot, Info } from 'lucide-react';
import ChatMessage from '../components/ChatMessage';
import MessageInput from '../components/MessageInput';
import { getAgent, sendMessage } from '../services/api';

export default function Chat() {
    const { agentId } = useParams();
    const navigate = useNavigate();
    const messagesEndRef = useRef(null);
    const messagesContainerRef = useRef(null);

    const [agent, setAgent] = useState(null);
    const [messages, setMessages] = useState([]);
    const [loading, setLoading] = useState(true);
    const [sending, setSending] = useState(false);
    const [sessionId, setSessionId] = useState(null);
    const [error, setError] = useState(null);

    useEffect(() => {
        loadAgent();
    }, [agentId]);

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const loadAgent = async () => {
        try {
            setLoading(true);
            const response = await getAgent(agentId);
            setAgent(response.data);
        } catch (err) {
            console.error('Failed to load agent:', err);
            setError('Agent not found');
        } finally {
            setLoading(false);
        }
    };

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    const handleSendMessage = async (content) => {
        const userMessage = {
            sender: 'user',
            content,
            timestamp: new Date().toISOString(),
        };

        setMessages(prev => [...prev, userMessage]);
        setSending(true);
        setError(null);

        try {
            const response = await sendMessage({
                agent_id: parseInt(agentId),
                session_id: sessionId,
                message: content,
            });

            if (!sessionId) {
                setSessionId(response.data.session_id);
            }

            const agentMessage = {
                sender: 'agent',
                content: response.data.response,
                timestamp: new Date().toISOString(),
                response_time_ms: response.data.response_time_ms,
            };

            setMessages(prev => [...prev, agentMessage]);
        } catch (err) {
            console.error('Failed to send message:', err);
            setError('Failed to get response. Please try again.');
            // Remove the optimistic user message on error
            setMessages(prev => prev.slice(0, -1));
        } finally {
            setSending(false);
        }
    };

    if (loading) {
        return (
            <div className="flex flex-col items-center justify-center h-[60vh] space-y-4">
                <Loader className="w-10 h-10 animate-spin text-primary-600" />
                <p className="text-gray-600 dark:text-gray-400">Loading agent...</p>
            </div>
        );
    }

    if (!agent) {
        return (
            <div className="flex flex-col items-center justify-center h-[60vh] space-y-4">
                <p className="text-red-600 dark:text-red-400">Agent not found</p>
                <button onClick={() => navigate('/')} className="btn-primary">
                    Back to Agents
                </button>
            </div>
        );
    }

    return (
        <div className="flex flex-col h-[calc(100vh-8rem)]">
            {/* Header */}
            <div className="mb-4">
                <button
                    onClick={() => navigate('/')}
                    className="flex items-center space-x-2 text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white mb-4 transition-colors"
                >
                    <ArrowLeft className="w-5 h-5" />
                    <span>Back to Agents</span>
                </button>

                <div className="flex items-center space-x-4">
                    <div className="bg-gradient-to-br from-primary-500 to-blue-600 p-3 rounded-xl">
                        <Bot className="w-6 h-6 text-white" />
                    </div>
                    <div>
                        <h1 className="text-xl font-bold text-gray-900 dark:text-white">
                            {agent.name}
                        </h1>
                        <p className="text-sm text-gray-600 dark:text-gray-400 line-clamp-1">
                            {agent.description}
                        </p>
                    </div>
                </div>
            </div>

            {/* Chat Container */}
            <div className="flex-1 bg-white dark:bg-gray-800 rounded-xl shadow-lg overflow-hidden flex flex-col">
                {/* Messages */}
                <div
                    ref={messagesContainerRef}
                    className="flex-1 overflow-y-auto p-6 space-y-4"
                >
                    {messages.length === 0 ? (
                        <div className="flex flex-col items-center justify-center h-full text-center space-y-4">
                            <div className="bg-gray-100 dark:bg-gray-700 p-4 rounded-full">
                                <Bot className="w-10 h-10 text-gray-400" />
                            </div>
                            <div>
                                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-1">
                                    Start a conversation
                                </h3>
                                <p className="text-gray-600 dark:text-gray-400 text-sm max-w-md">
                                    Send a message to begin chatting with {agent.name}
                                </p>
                            </div>
                            <div className="flex items-center space-x-2 text-xs text-gray-500 dark:text-gray-400 bg-gray-100 dark:bg-gray-700 px-3 py-2 rounded-lg">
                                <Info className="w-4 h-4" />
                                <span>Powered by GPT-4</span>
                            </div>
                        </div>
                    ) : (
                        <>
                            {messages.map((message, index) => (
                                <ChatMessage key={index} message={message} />
                            ))}
                            {sending && (
                                <div className="flex items-center space-x-2 text-gray-500 dark:text-gray-400">
                                    <Loader className="w-4 h-4 animate-spin" />
                                    <span className="text-sm">Agent is thinking...</span>
                                </div>
                            )}
                            <div ref={messagesEndRef} />
                        </>
                    )}
                </div>

                {/* Error Message */}
                {error && (
                    <div className="px-6 py-2 bg-red-50 dark:bg-red-900/20 border-t border-red-200 dark:border-red-800">
                        <p className="text-sm text-red-600 dark:text-red-400">{error}</p>
                    </div>
                )}

                {/* Input */}
                <div className="border-t border-gray-200 dark:border-gray-700 p-4 bg-gray-50 dark:bg-gray-800/50">
                    <MessageInput
                        onSend={handleSendMessage}
                        disabled={sending}
                        placeholder={`Message ${agent.name}...`}
                    />
                </div>
            </div>
        </div>
    );
}
