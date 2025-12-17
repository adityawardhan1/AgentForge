import React from 'react';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

export default function StatCard({ title, value, icon: Icon, change, trend, subtitle }) {
    const getTrendIcon = () => {
        if (trend === 'up') return <TrendingUp className="w-4 h-4" />;
        if (trend === 'down') return <TrendingDown className="w-4 h-4" />;
        return <Minus className="w-4 h-4" />;
    };

    const getTrendColor = () => {
        if (trend === 'up') return 'text-green-600 bg-green-100 dark:bg-green-900/50 dark:text-green-400';
        if (trend === 'down') return 'text-red-600 bg-red-100 dark:bg-red-900/50 dark:text-red-400';
        return 'text-gray-600 bg-gray-100 dark:bg-gray-700 dark:text-gray-400';
    };

    return (
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-md p-6 hover:shadow-lg transition-shadow">
            <div className="flex items-start justify-between mb-3">
                <p className="text-sm font-medium text-gray-600 dark:text-gray-400">
                    {title}
                </p>
                {Icon && (
                    <div className="p-2 bg-primary-100 dark:bg-primary-900/50 rounded-lg">
                        <Icon className="w-5 h-5 text-primary-600 dark:text-primary-400" />
                    </div>
                )}
            </div>

            <p className="text-3xl font-bold text-gray-900 dark:text-white mb-1">
                {value ?? 'N/A'}
            </p>

            {subtitle && (
                <p className="text-xs text-gray-500 dark:text-gray-400 mb-2">
                    {subtitle}
                </p>
            )}

            {change && (
                <div className={`inline-flex items-center space-x-1 px-2 py-1 rounded-full text-xs font-medium ${getTrendColor()}`}>
                    {getTrendIcon()}
                    <span>{change}</span>
                </div>
            )}
        </div>
    );
}
