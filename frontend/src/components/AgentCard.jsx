import React from 'react';
import { Link } from 'react-router-dom';
import { Bot, MessageSquare, Settings, Trash2 } from 'lucide-react';

export default function AgentCard({ agent, onDelete }) {
    const handleDelete = (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (window.confirm(`Are you sure you want to delete "${agent.name}"?`)) {
            onDelete?.(agent.id);
        }
    };

    return (
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-md hover:shadow-xl transition-all duration-300 overflow-hidden group">
            {/* Card Header */}
            <div className="bg-gradient-to-r from-primary-500 to-blue-600 p-4">
                <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                        <div className="bg-white/20 backdrop-blur p-2 rounded-lg">
                            <Bot className="w-6 h-6 text-white" />
                        </div>
                        <div>
                            <h3 className="text-lg font-semibold text-white truncate max-w-[180px]">
                                {agent.name}
                            </h3>
                            <span className={`inline-block px-2 py-0.5 text-xs rounded-full ${agent.is_active
                                    ? 'bg-green-400/30 text-green-100'
                                    : 'bg-gray-400/30 text-gray-100'
                                }`}>
                                {agent.is_active ? 'Active' : 'Inactive'}
                            </span>
                        </div>
                    </div>

                    {/* Actions */}
                    <div className="flex items-center space-x-1 opacity-0 group-hover:opacity-100 transition-opacity">
                        <Link
                            to={`/edit-agent/${agent.id}`}
                            className="p-1.5 hover:bg-white/20 rounded-lg transition-colors"
                            title="Settings"
                        >
                            <Settings className="w-4 h-4 text-white" />
                        </Link>
                        <button
                            onClick={handleDelete}
                            className="p-1.5 hover:bg-red-500/50 rounded-lg transition-colors"
                            title="Delete"
                        >
                            <Trash2 className="w-4 h-4 text-white" />
                        </button>
                    </div>
                </div>
            </div>

            {/* Card Body */}
            <div className="p-4">
                <p className="text-gray-600 dark:text-gray-400 text-sm line-clamp-2 h-10 mb-4">
                    {agent.description || 'No description provided'}
                </p>

                <div className="flex items-center justify-between text-sm text-gray-500 dark:text-gray-400 mb-4">
                    <div className="flex items-center space-x-1">
                        <MessageSquare className="w-4 h-4" />
                        <span>{agent.total_conversations || 0} chats</span>
                    </div>
                    <span className="text-xs">
                        Created {new Date(agent.created_at).toLocaleDateString()}
                    </span>
                </div>

                <Link
                    to={`/chat/${agent.id}`}
                    className="block w-full text-center bg-primary-600 hover:bg-primary-700 text-white font-medium py-2.5 px-4 rounded-lg transition-colors"
                >
                    Start Chat
                </Link>
            </div>
        </div>
    );
}
