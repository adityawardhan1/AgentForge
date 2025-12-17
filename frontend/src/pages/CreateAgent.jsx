import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Save, Bot, Sparkles } from 'lucide-react';
import { createAgent } from '../services/api';

export default function CreateAgent() {
    const navigate = useNavigate();
    const [loading, setLoading] = useState(false);
    const [formData, setFormData] = useState({
        name: '',
        description: '',
        system_prompt: '',
        temperature: 0.7,
        max_tokens: 500,
    });

    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            setLoading(true);
            await createAgent(formData);
            navigate('/');
        } catch (err) {
            console.error('Failed to create agent:', err);
            alert('Failed to create agent. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const handleChange = (e) => {
        const { name, value, type } = e.target;
        setFormData(prev => ({
            ...prev,
            [name]: type === 'number' ? parseFloat(value) : value
        }));
    };

    const examplePrompts = [
        {
            name: 'Customer Support',
            prompt: 'You are a friendly and professional customer support agent. Help users with their questions, troubleshoot issues, and provide clear solutions. Be patient, empathetic, and always aim to resolve the customer\'s concern.'
        },
        {
            name: 'Sales Assistant',
            prompt: 'You are a knowledgeable sales assistant. Help customers find the right products, answer questions about features and pricing, and guide them through the purchasing process. Be helpful without being pushy.'
        },
        {
            name: 'Technical Expert',
            prompt: 'You are a technical support specialist with deep knowledge of software and technology. Provide detailed technical explanations, debugging steps, and solutions. Adapt your language based on the user\'s technical level.'
        },
    ];

    const applyTemplate = (template) => {
        setFormData(prev => ({
            ...prev,
            name: template.name + ' Agent',
            system_prompt: template.prompt,
        }));
    };

    return (
        <div>
            {/* Back Button */}
            <button
                onClick={() => navigate('/')}
                className="flex items-center space-x-2 text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white mb-6 transition-colors"
            >
                <ArrowLeft className="w-5 h-5" />
                <span>Back to Agents</span>
            </button>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Form */}
                <div className="lg:col-span-2">
                    <div className="bg-white dark:bg-gray-800 rounded-xl shadow-md p-6">
                        <div className="flex items-center space-x-3 mb-6">
                            <div className="bg-gradient-to-br from-primary-500 to-blue-600 p-3 rounded-xl">
                                <Bot className="w-6 h-6 text-white" />
                            </div>
                            <div>
                                <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
                                    Create New Agent
                                </h1>
                                <p className="text-gray-600 dark:text-gray-400 text-sm">
                                    Configure your AI agent's personality and behavior
                                </p>
                            </div>
                        </div>

                        <form onSubmit={handleSubmit} className="space-y-6">
                            <div>
                                <label className="label">Agent Name *</label>
                                <input
                                    type="text"
                                    name="name"
                                    value={formData.name}
                                    onChange={handleChange}
                                    required
                                    placeholder="e.g., Customer Support Bot"
                                    className="input"
                                />
                            </div>

                            <div>
                                <label className="label">Description *</label>
                                <textarea
                                    name="description"
                                    value={formData.description}
                                    onChange={handleChange}
                                    required
                                    rows={3}
                                    placeholder="Describe what this agent does and its purpose..."
                                    className="input"
                                />
                            </div>

                            <div>
                                <label className="label">System Prompt *</label>
                                <textarea
                                    name="system_prompt"
                                    value={formData.system_prompt}
                                    onChange={handleChange}
                                    required
                                    rows={6}
                                    placeholder="You are a helpful customer support agent. You should be friendly, professional, and concise..."
                                    className="input font-mono text-sm"
                                />
                                <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
                                    Define how your agent should behave and respond to users
                                </p>
                            </div>

                            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                                <div>
                                    <label className="label">Temperature</label>
                                    <input
                                        type="number"
                                        name="temperature"
                                        value={formData.temperature}
                                        onChange={handleChange}
                                        min="0"
                                        max="1"
                                        step="0.1"
                                        className="input"
                                    />
                                    <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                                        0 = focused & deterministic, 1 = creative & varied
                                    </p>
                                </div>

                                <div>
                                    <label className="label">Max Tokens</label>
                                    <input
                                        type="number"
                                        name="max_tokens"
                                        value={formData.max_tokens}
                                        onChange={handleChange}
                                        min="50"
                                        max="2000"
                                        step="50"
                                        className="input"
                                    />
                                    <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                                        Maximum length of agent responses
                                    </p>
                                </div>
                            </div>

                            <div className="flex items-center space-x-4 pt-4 border-t border-gray-200 dark:border-gray-700">
                                <button
                                    type="submit"
                                    disabled={loading}
                                    className="flex items-center space-x-2 bg-gradient-to-r from-primary-500 to-blue-600 hover:from-primary-600 hover:to-blue-700 text-white px-6 py-2.5 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg hover:shadow-xl"
                                >
                                    <Save className="w-5 h-5" />
                                    <span>{loading ? 'Creating...' : 'Create Agent'}</span>
                                </button>

                                <button
                                    type="button"
                                    onClick={() => navigate('/')}
                                    className="btn-secondary"
                                >
                                    Cancel
                                </button>
                            </div>
                        </form>
                    </div>
                </div>

                {/* Templates Sidebar */}
                <div className="lg:col-span-1">
                    <div className="bg-white dark:bg-gray-800 rounded-xl shadow-md p-6 sticky top-24">
                        <div className="flex items-center space-x-2 mb-4">
                            <Sparkles className="w-5 h-5 text-primary-500" />
                            <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
                                Quick Templates
                            </h2>
                        </div>
                        <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
                            Click a template to pre-fill the form
                        </p>
                        <div className="space-y-3">
                            {examplePrompts.map((template, index) => (
                                <button
                                    key={index}
                                    type="button"
                                    onClick={() => applyTemplate(template)}
                                    className="w-full text-left p-3 rounded-lg border border-gray-200 dark:border-gray-700 hover:border-primary-500 dark:hover:border-primary-500 hover:bg-primary-50 dark:hover:bg-primary-900/20 transition-all"
                                >
                                    <p className="font-medium text-gray-900 dark:text-white text-sm">
                                        {template.name}
                                    </p>
                                    <p className="text-xs text-gray-500 dark:text-gray-400 mt-1 line-clamp-2">
                                        {template.prompt}
                                    </p>
                                </button>
                            ))}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
