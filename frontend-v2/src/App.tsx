import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navigation from './components/Navigation';
import Dashboard from './pages/Dashboard';
import Transcribe from './pages/Transcribe';
import LegalMode from './pages/LegalMode';
import JarvisAgent from './pages/JarvisAgent';

function App() {
  return (
    <Router>
      <div className="flex bg-lumina-base min-h-screen text-slate-200">
        <Navigation />
        <main className="flex-1 md:ml-64 p-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/transcribe" element={<Transcribe />} />
            <Route path="/legal" element={<LegalMode />} />
            <Route path="/agent" element={<JarvisAgent />} />
            <Route path="/history" element={<div className="p-8 text-center text-slate-500">History Module Loading...</div>} />
            <Route path="/settings" element={<div className="p-8 text-center text-slate-500">Settings Module Loading...</div>} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
