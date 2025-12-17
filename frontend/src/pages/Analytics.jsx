import React, { useEffect, useState } from 'react';
import { Loader, MessageSquare, Bot, TrendingUp, Clock, Users, CheckCircle } from 'lucide-react';
import StatCard from '../components/StatCard';
import AnalyticsChart from '../components/AnalyticsChart';
import { getDashboardAnalytics } from '../services/api';

export default function Analytics() {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        loadAnalytics();
    }, []);

    const loadAnalytics = async () => {
        try {
            setLoading(true);
            setError(null);
            const response = await getDashboardAnalytics();
            setData(response.data);
        } catch (err) {
            console.error('Failed to load analytics:', err);
            setError('Failed to load analytics. Is the backend running?');
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="flex flex-col items-center justify-center h-64 space-y-4">
                <Loader className="w-10 h-10 animate-spin text-primary-600" />
                <p className="text-gray-600 dark:text-gray-400">Loading analytics...</p>
            </div>
        );
    }

    if (error) {
        return (
            <div className="flex flex-col items-center justify-center h-64 space-y-4">
                <p className="text-red-600 dark:text-red-400">{error}</p>
                <button onClick={loadAnalytics} className="btn-primary">
                    Retry
                </button>
            </div>
        );
    }

    if (!data) {
        return null;
    }

    const { overview, messages_by_agent, conversations_timeline, status_breakdown } = data;

    // Chart data for messages by agent
    const messagesChartData = {
        labels: messages_by_agent?.map(item => item.name) || [],
        datasets: [{
            label: 'Messages',
            data: messages_by_agent?.map(item => item.message_count) || [],
            backgroundColor: 'rgba(14, 165, 233, 0.7)',
            borderColor: 'rgba(14, 165, 233, 1)',
            borderWidth: 2,
            borderRadius: 8,
        }],
    };

    // Chart data for conversations timeline
    const timelineChartData = {
        labels: conversations_timeline?.map(item => item.day || item.date) || [],
        datasets: [{
            label: 'Conversations',
            data: conversations_timeline?.map(item => item.count) || [],
            backgroundColor: 'rgba(99, 102, 241, 0.2)',
            borderColor: 'rgba(99, 102, 241, 1)',
            borderWidth: 2,
            fill: true,
            tension: 0.4,
        }],
    };

    return (
        <div>
            {/* Header */}
            <div className="mb-8">
                <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
                    Analytics Dashboard
                </h1>
                <p className="text-gray-600 dark:text-gray-400 mt-1">
                    Track your agents' performance and user interactions
                </p>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                <StatCard
                    title="Total Agents"
                    value={overview.total_agents}
                    icon={Bot}
                    subtitle="Active AI agents"
                />
                <StatCard
                    title="Total Conversations"
                    value={overview.total_conversations}
                    icon={MessageSquare}
                    subtitle={`${overview.recent_conversations || 0} this week`}
                    change={overview.recent_conversations > 0 ? `+${overview.recent_conversations}` : undefined}
                    trend={overview.recent_conversations > 0 ? 'up' : undefined}
                />
                <StatCard
                    title="Avg. Response Time"
                    value={overview.average_response_time_ms
                        ? `${Math.round(overview.average_response_time_ms)}ms`
                        : 'N/A'
                    }
                    icon={Clock}
                    subtitle="AI response latency"
                />
                <StatCard
                    title="Resolution Rate"
                    value={overview.resolution_rate
                        ? `${overview.resolution_rate}%`
                        : 'N/A'
                    }
                    icon={CheckCircle}
                    subtitle="Conversations resolved"
                />
            </div>

            {/* Charts Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
                {messages_by_agent?.length > 0 ? (
                    <AnalyticsChart
                        data={messagesChartData}
                        title="Messages by Agent"
                        type="bar"
                    />
                ) : (
                    <div className="bg-white dark:bg-gray-800 rounded-xl shadow-md p-6 flex items-center justify-center h-[300px]">
                        <p className="text-gray-500 dark:text-gray-400">No message data yet</p>
                    </div>
                )}

                {conversations_timeline?.length > 0 ? (
                    <AnalyticsChart
                        data={timelineChartData}
                        title="Conversations Over Time"
                        type="line"
                    />
                ) : (
                    <div className="bg-white dark:bg-gray-800 rounded-xl shadow-md p-6 flex items-center justify-center h-[300px]">
                        <p className="text-gray-500 dark:text-gray-400">No conversation data yet</p>
                    </div>
                )}
            </div>

            {/* Status Breakdown */}
            {status_breakdown?.length > 0 && (
                <div className="bg-white dark:bg-gray-800 rounded-xl shadow-md p-6">
                    <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                        Conversation Status
                    </h2>
                    <div className="flex flex-wrap gap-4">
                        {status_breakdown.map((item, index) => (
                            <div
                                key={index}
                                className="flex items-center space-x-2 bg-gray-100 dark:bg-gray-700 px-4 py-2 rounded-lg"
                            >
                                <span className={`w-3 h-3 rounded-full ${item.status === 'resolved' ? 'bg-green-500' :
                                        item.status === 'active' ? 'bg-blue-500' :
                                            item.status === 'escalated' ? 'bg-orange-500' : 'bg-gray-500'
                                    }`} />
                                <span className="text-gray-700 dark:text-gray-300 capitalize">
                                    {item.status}
                                </span>
                                <span className="font-semibold text-gray-900 dark:text-white">
                                    {item.count}
                                </span>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Empty State */}
            {overview.total_conversations === 0 && (
                <div className="text-center py-12 bg-gray-50 dark:bg-gray-800/50 rounded-xl mt-8">
                    <Users className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                    <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
                        No analytics data yet
                    </h3>
                    <p className="text-gray-600 dark:text-gray-400">
                        Start conversations with your agents to see analytics
                    </p>
                </div>
            )}
        </div>
    );
}
