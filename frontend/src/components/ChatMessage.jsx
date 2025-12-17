import React from 'react';
import { Bot, User } from 'lucide-react';

export default function ChatMessage({ message }) {
    const isUser = message.sender === 'user';

    return (
        <div className={`flex items-start space-x-3 ${isUser ? 'flex-row-reverse space-x-reverse' : ''}`}>
            {/* Avatar */}
            <div className={`flex-shrink-0 w-9 h-9 rounded-full flex items-center justify-center shadow-md ${isUser
                    ? 'bg-gradient-to-br from-primary-500 to-blue-600'
                    : 'bg-gradient-to-br from-gray-600 to-gray-800'
                }`}>
                {isUser
                    ? <User className="w-5 h-5 text-white" />
                    : <Bot className="w-5 h-5 text-white" />
                }
            </div>

            {/* Message Content */}
            <div className={`flex-1 max-w-[75%] ${isUser ? 'text-right' : ''}`}>
                <div className={`inline-block px-4 py-3 rounded-2xl ${isUser
                        ? 'bg-gradient-to-br from-primary-500 to-blue-600 text-white rounded-tr-md'
                        : 'bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-white rounded-tl-md'
                    }`}>
                    <p className="whitespace-pre-wrap text-sm leading-relaxed">{message.content}</p>
                </div>

                {/* Timestamp and response time */}
                <div className={`flex items-center space-x-2 mt-1 text-xs text-gray-500 dark:text-gray-400 ${isUser ? 'justify-end' : ''
                    }`}>
                    <span>
                        {message.timestamp
                            ? new Date(message.timestamp).toLocaleTimeString([], {
                                hour: '2-digit',
                                minute: '2-digit'
                            })
                            : 'Just now'
                        }
                    </span>
                    {message.response_time_ms && (
                        <span className="text-primary-500">
                            • {message.response_time_ms}ms
                        </span>
                    )}
                </div>
            </div>
        </div>
    );
}
