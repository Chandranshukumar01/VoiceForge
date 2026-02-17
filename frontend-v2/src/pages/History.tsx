import React, { useState, useEffect } from 'react';
import GlassCard from '../components/GlassCard';
import { 
  History, 
  Search, 
  Filter, 
  Download, 
  Trash2, 
  Play, 
  FileText,
  Calendar,
  Clock,
  MoreVertical
} from 'lucide-react';

interface Transcript {
  id: string;
  title: string;
  date: string;
  duration: string;
  language: string;
  status: 'completed' | 'processing' | 'error';
  preview: string;
}

const HistoryPage: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [filterStatus, setFilterStatus] = useState<string>('all');
  const [selectedItems, setSelectedItems] = useState<string[]>([]);
  const [transcripts, setTranscripts] = useState<Transcript[]>([
    {
      id: '1',
      title: 'Q4 Budget Review Meeting',
      date: '2026-02-12T14:30:00',
      duration: '45:23',
      language: 'en-US',
      status: 'completed',
      preview: 'We discussed the Q4 budget allocation across departments...'
    },
    {
      id: '2',
      title: 'Product Strategy Discussion',
      date: '2026-02-11T10:00:00',
      duration: '32:15',
      language: 'en-US',
      status: 'completed',
      preview: 'The roadmap for the next quarter includes AI features...'
    },
    {
      id: '3',
      title: 'Client Call - Acme Corp',
      date: '2026-02-10T16:45:00',
      duration: '18:30',
      language: 'en-US',
      status: 'processing',
      preview: 'Processing transcript...'
    },
    {
      id: '4',
      title: 'Weekly Team Standup',
      date: '2026-02-09T09:00:00',
      duration: '12:45',
      language: 'en-US',
      status: 'completed',
      preview: 'Updates from engineering, design, and marketing teams...'
    },
    {
      id: '5',
      title: 'Legal Review - Contract Draft',
      date: '2026-02-08T11:20:00',
      duration: '28:00',
      language: 'en-US',
      status: 'error',
      preview: 'Error processing audio file...'
    }
  ]);

  const filteredTranscripts = transcripts.filter(t => {
    const matchesSearch = t.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         t.preview.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesFilter = filterStatus === 'all' || t.status === filterStatus;
    return matchesSearch && matchesFilter;
  });

  const handleSelectItem = (id: string) => {
    setSelectedItems(prev => 
      prev.includes(id) ? prev.filter(i => i !== id) : [...prev, id]
    );
  };

  const handleSelectAll = () => {
    if (selectedItems.length === filteredTranscripts.length) {
      setSelectedItems([]);
    } else {
      setSelectedItems(filteredTranscripts.map(t => t.id));
    }
  };

  const handleDeleteSelected = () => {
    setTranscripts(prev => prev.filter(t => !selectedItems.includes(t.id)));
    setSelectedItems([]);
  };

  const handleExport = (format: 'txt' | 'srt' | 'pdf') => {
    console.log(`Exporting ${selectedItems.length} items as ${format}`);
    // TODO: Implement actual export
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
      month: 'short', 
      day: 'numeric',
      year: 'numeric'
    });
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'text-green-400 bg-green-500/20';
      case 'processing': return 'text-yellow-400 bg-yellow-500/20';
      case 'error': return 'text-red-400 bg-red-500/20';
      default: return 'text-slate-400 bg-slate-500/20';
    }
  };

  return (
    <div className="min-h-screen bg-lumina-gradient text-white p-8">
      <div className="max-w-7xl mx-auto space-y-8">
        {/* Header */}
        <header className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <History className="w-10 h-10 text-lumina-accent" />
            <div>
              <h1 className="text-4xl font-bold">Transcript History</h1>
              <p className="text-slate-400">Manage and export your transcription history</p>
            </div>
          </div>
          <div className="flex items-center space-x-4">
            <span className="text-slate-400">{transcripts.length} transcripts</span>
          </div>
        </header>

        {/* Search and Filter Bar */}
        <GlassCard className="p-4">
          <div className="flex flex-wrap items-center gap-4">
            <div className="flex-1 min-w-[300px] relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
              <input
                type="text"
                placeholder="Search transcripts..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-10 pr-4 py-2 bg-slate-900/50 border border-lumina-border rounded-xl focus:outline-none focus:ring-2 focus:ring-lumina-accent"
              />
            </div>
            
            <div className="flex items-center gap-2">
              <Filter className="w-5 h-5 text-slate-400" />
              <select
                value={filterStatus}
                onChange={(e) => setFilterStatus(e.target.value)}
                className="px-4 py-2 bg-slate-900/50 border border-lumina-border rounded-xl focus:outline-none focus:ring-2 focus:ring-lumina-accent"
              >
                <option value="all">All Status</option>
                <option value="completed">Completed</option>
                <option value="processing">Processing</option>
                <option value="error">Error</option>
              </select>
            </div>
          </div>
        </GlassCard>

        {/* Bulk Actions */}
        {selectedItems.length > 0 && (
          <GlassCard className="p-4 border-lumina-accent/50">
            <div className="flex items-center justify-between">
              <span className="text-lumina-accent font-semibold">
                {selectedItems.length} selected
              </span>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => handleExport('txt')}
                  className="px-4 py-2 bg-lumina-accent/20 hover:bg-lumina-accent/30 text-lumina-accent rounded-xl transition-all flex items-center gap-2"
                >
                  <FileText className="w-4 h-4" />
                  TXT
                </button>
                <button
                  onClick={() => handleExport('srt')}
                  className="px-4 py-2 bg-lumina-accent/20 hover:bg-lumina-accent/30 text-lumina-accent rounded-xl transition-all"
                >
                  SRT
                </button>
                <button
                  onClick={() => handleExport('pdf')}
                  className="px-4 py-2 bg-lumina-accent/20 hover:bg-lumina-accent/30 text-lumina-accent rounded-xl transition-all"
                >
                  PDF
                </button>
                <button
                  onClick={handleDeleteSelected}
                  className="px-4 py-2 bg-red-500/20 hover:bg-red-500/30 text-red-400 rounded-xl transition-all flex items-center gap-2"
                >
                  <Trash2 className="w-4 h-4" />
                  Delete
                </button>
              </div>
            </div>
          </GlassCard>
        )}

        {/* Transcript List */}
        <GlassCard className="p-0 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-slate-900/50 border-b border-lumina-border">
                <tr>
                  <th className="p-4 text-left">
                    <input
                      type="checkbox"
                      checked={selectedItems.length === filteredTranscripts.length && filteredTranscripts.length > 0}
                      onChange={handleSelectAll}
                      className="w-4 h-4 rounded border-lumina-border bg-slate-900/50"
                    />
                  </th>
                  <th className="p-4 text-left font-semibold text-slate-300">Title</th>
                  <th className="p-4 text-left font-semibold text-slate-300">Date</th>
                  <th className="p-4 text-left font-semibold text-slate-300">Duration</th>
                  <th className="p-4 text-left font-semibold text-slate-300">Status</th>
                  <th className="p-4 text-left font-semibold text-slate-300">Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredTranscripts.map((transcript) => (
                  <tr 
                    key={transcript.id} 
                    className="border-b border-lumina-border/50 hover:bg-slate-900/30 transition-colors"
                  >
                    <td className="p-4">
                      <input
                        type="checkbox"
                        checked={selectedItems.includes(transcript.id)}
                        onChange={() => handleSelectItem(transcript.id)}
                        className="w-4 h-4 rounded border-lumina-border bg-slate-900/50"
                      />
                    </td>
                    <td className="p-4">
                      <div className="space-y-1">
                        <div className="font-semibold text-white">{transcript.title}</div>
                        <div className="text-sm text-slate-400 line-clamp-1">{transcript.preview}</div>
                      </div>
                    </td>
                    <td className="p-4">
                      <div className="flex items-center gap-2 text-slate-300">
                        <Calendar className="w-4 h-4 text-slate-500" />
                        {formatDate(transcript.date)}
                      </div>
                    </td>
                    <td className="p-4">
                      <div className="flex items-center gap-2 text-slate-300">
                        <Clock className="w-4 h-4 text-slate-500" />
                        {transcript.duration}
                      </div>
                    </td>
                    <td className="p-4">
                      <span className={`px-3 py-1 rounded-full text-sm font-medium capitalize ${getStatusColor(transcript.status)}`}>
                        {transcript.status}
                      </span>
                    </td>
                    <td className="p-4">
                      <div className="flex items-center gap-2">
                        <button
                          className="p-2 hover:bg-lumina-accent/20 rounded-lg transition-colors text-lumina-accent"
                          title="Play"
                        >
                          <Play className="w-4 h-4" />
                        </button>
                        <button
                          className="p-2 hover:bg-lumina-accent/20 rounded-lg transition-colors text-lumina-accent"
                          title="Download"
                        >
                          <Download className="w-4 h-4" />
                        </button>
                        <button
                          className="p-2 hover:bg-red-500/20 rounded-lg transition-colors text-red-400"
                          title="Delete"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          
          {filteredTranscripts.length === 0 && (
            <div className="p-12 text-center">
              <History className="w-12 h-12 text-slate-600 mx-auto mb-4" />
              <p className="text-slate-400">No transcripts found</p>
              <p className="text-slate-500 text-sm mt-2">
                {searchQuery ? 'Try adjusting your search or filters' : 'Start transcribing to see history here'}
              </p>
            </div>
          )}
        </GlassCard>

        {/* Pagination */}
        {filteredTranscripts.length > 0 && (
          <div className="flex items-center justify-between">
            <span className="text-slate-400 text-sm">
              Showing {filteredTranscripts.length} of {transcripts.length} transcripts
            </span>
            <div className="flex items-center gap-2">
              <button className="px-4 py-2 bg-slate-900/50 border border-lumina-border rounded-xl text-slate-400 hover:text-white transition-colors disabled:opacity-50" disabled>
                Previous
              </button>
              <button className="px-4 py-2 bg-slate-900/50 border border-lumina-border rounded-xl text-slate-400 hover:text-white transition-colors disabled:opacity-50" disabled>
                Next
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default HistoryPage;
