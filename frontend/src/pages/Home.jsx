import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Plus, Loader, RefreshCw, Bot } from 'lucide-react';
import AgentCard from '../components/AgentCard';
import { getAgents, deleteAgent } from '../services/api';

export default function Home() {
    const [agents, setAgents] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        loadAgents();
    }, []);

    const loadAgents = async () => {
        try {
            setLoading(true);
            setError(null);
            const response = await getAgents();
            setAgents(response.data.results || response.data);
        } catch (err) {
            setError('Failed to load agents. Is the backend running?');
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    const handleDelete = async (agentId) => {
        try {
            await deleteAgent(agentId);
            setAgents(agents.filter(a => a.id !== agentId));
        } catch (err) {
            alert('Failed to delete agent');
            console.error(err);
        }
    };

    if (loading) {
        return (
            <div className="flex flex-col items-center justify-center h-64 space-y-4">
                <Loader className="w-10 h-10 animate-spin text-primary-600" />
                <p className="text-gray-600 dark:text-gray-400">Loading agents...</p>
            </div>
        );
    }

    if (error) {
        return (
            <div className="flex flex-col items-center justify-center h-64 space-y-4">
                <div className="text-center">
                    <p className="text-red-600 dark:text-red-400 mb-4">{error}</p>
                    <button
                        onClick={loadAgents}
                        className="inline-flex items-center space-x-2 btn-primary"
                    >
                        <RefreshCw className="w-4 h-4" />
                        <span>Retry</span>
                    </button>
                </div>
            </div>
        );
    }

    return (
        <div>
            {/* Header */}
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-8">
                <div>
                    <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
                        Your AI Agents
                    </h1>
                    <p className="text-gray-600 dark:text-gray-400 mt-1">
                        Create, manage, and deploy conversational AI agents
                    </p>
                </div>
                <Link
                    to="/create-agent"
                    className="inline-flex items-center justify-center space-x-2 bg-gradient-to-r from-primary-500 to-blue-600 hover:from-primary-600 hover:to-blue-700 text-white px-5 py-2.5 rounded-lg transition-all shadow-lg hover:shadow-xl"
                >
                    <Plus className="w-5 h-5" />
                    <span>Create Agent</span>
                </Link>
            </div>

            {/* Agent Grid or Empty State */}
            {agents.length === 0 ? (
                <div className="text-center py-16">
                    <div className="bg-gray-100 dark:bg-gray-800 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6">
                        <Bot className="w-10 h-10 text-gray-400" />
                    </div>
                    <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-2">
                        No agents yet
                    </h3>
                    <p className="text-gray-600 dark:text-gray-400 mb-6 max-w-md mx-auto">
                        Create your first AI agent to start building intelligent conversational experiences.
                    </p>
                    <Link
                        to="/create-agent"
                        className="inline-flex items-center space-x-2 bg-gradient-to-r from-primary-500 to-blue-600 hover:from-primary-600 hover:to-blue-700 text-white px-6 py-3 rounded-lg transition-all shadow-lg hover:shadow-xl"
                    >
                        <Plus className="w-5 h-5" />
                        <span>Create Your First Agent</span>
                    </Link>
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {agents.map((agent) => (
                        <AgentCard
                            key={agent.id}
                            agent={agent}
                            onDelete={handleDelete}
                        />
                    ))}
                </div>
            )}
        </div>
    );
}
