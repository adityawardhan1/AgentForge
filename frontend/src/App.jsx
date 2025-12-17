import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Home from './pages/Home';
import CreateAgent from './pages/CreateAgent';
import Chat from './pages/Chat';
import Analytics from './pages/Analytics';

export default function App() {
    return (
        <BrowserRouter>
            <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
                <Navbar />
                <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                    <Routes>
                        <Route path="/" element={<Home />} />
                        <Route path="/create-agent" element={<CreateAgent />} />
                        <Route path="/chat/:agentId" element={<Chat />} />
                        <Route path="/analytics" element={<Analytics />} />
                    </Routes>
                </main>
            </div>
        </BrowserRouter>
    );
}
