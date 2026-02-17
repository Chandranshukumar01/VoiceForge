import React, { useState } from 'react';
import GlassCard from '../components/GlassCard';
import { 
  Settings, 
  User, 
  Bell, 
  Palette, 
  Globe, 
  Cpu, 
  Shield, 
  Key,
  Save,
  Check
} from 'lucide-react';

const SettingsPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState('profile');
  const [saved, setSaved] = useState(false);
  
  // Profile settings
  const [profile, setProfile] = useState({
    name: 'John Doe',
    email: 'john@example.com',
    company: 'Acme Corp',
    timezone: 'America/New_York'
  });
  
  // API settings
  const [apiKey, setApiKey] = useState('vf_live_************************');
  const [webhookUrl, setWebhookUrl] = useState('');
  
  // Preferences
  const [preferences, setPreferences] = useState({
    theme: 'dark',
    language: 'en-US',
    autoSave: true,
    emailNotifications: true,
    pushNotifications: false
  });
  
  // Model preferences
  const [modelPrefs, setModelPrefs] = useState({
    sttModel: 'whisper-large-v3',
    ttsVoice: 'en-US-Aria',
    quality: 'high',
    hardware: 'auto'
  });

  const handleSave = () => {
    // TODO: Implement actual save to backend
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  const tabs = [
    { id: 'profile', label: 'Profile', icon: User },
    { id: 'api', label: 'API & Integrations', icon: Key },
    { id: 'preferences', label: 'Preferences', icon: Palette },
    { id: 'models', label: 'AI Models', icon: Cpu },
    { id: 'notifications', label: 'Notifications', icon: Bell },
    { id: 'security', label: 'Security', icon: Shield },
  ];

  return (
    <div className="min-h-screen bg-lumina-gradient text-white p-8">
      <div className="max-w-6xl mx-auto space-y-8">
        {/* Header */}
        <header className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <Settings className="w-10 h-10 text-lumina-accent" />
            <div>
              <h1 className="text-4xl font-bold">Settings</h1>
              <p className="text-slate-400">Manage your account and application preferences</p>
            </div>
          </div>
          <button
            onClick={handleSave}
            className="flex items-center gap-2 px-6 py-3 bg-lumina-accent hover:bg-lumina-accent-hover text-white rounded-xl transition-all font-semibold"
          >
            {saved ? <Check className="w-5 h-5" /> : <Save className="w-5 h-5" />}
            {saved ? 'Saved!' : 'Save Changes'}
          </button>
        </header>

        <div className="flex gap-8">
          {/* Sidebar Navigation */}
          <div className="w-64 space-y-2">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all text-left ${
                    activeTab === tab.id
                      ? 'bg-lumina-accent/20 text-lumina-accent border border-lumina-accent/30'
                      : 'hover:bg-slate-800/50 text-slate-300'
                  }`}
                >
                  <Icon className="w-5 h-5" />
                  {tab.label}
                </button>
              );
            })}
          </div>

          {/* Main Content */}
          <div className="flex-1 space-y-6">
            {/* Profile Tab */}
            {activeTab === 'profile' && (
              <>
                <GlassCard className="p-6">
                  <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
                    <User className="w-5 h-5 text-lumina-accent" />
                    Profile Information
                  </h2>
                  <div className="grid grid-cols-2 gap-6">
                    <div className="space-y-2">
                      <label className="text-sm text-slate-400">Full Name</label>
                      <input
                        type="text"
                        value={profile.name}
                        onChange={(e) => setProfile({...profile, name: e.target.value})}
                        className="w-full px-4 py-3 bg-slate-900/50 border border-lumina-border rounded-xl focus:outline-none focus:ring-2 focus:ring-lumina-accent"
                      />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm text-slate-400">Email</label>
                      <input
                        type="email"
                        value={profile.email}
                        onChange={(e) => setProfile({...profile, email: e.target.value})}
                        className="w-full px-4 py-3 bg-slate-900/50 border border-lumina-border rounded-xl focus:outline-none focus:ring-2 focus:ring-lumina-accent"
                      />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm text-slate-400">Company</label>
                      <input
                        type="text"
                        value={profile.company}
                        onChange={(e) => setProfile({...profile, company: e.target.value})}
                        className="w-full px-4 py-3 bg-slate-900/50 border border-lumina-border rounded-xl focus:outline-none focus:ring-2 focus:ring-lumina-accent"
                      />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm text-slate-400">Timezone</label>
                      <select
                        value={profile.timezone}
                        onChange={(e) => setProfile({...profile, timezone: e.target.value})}
                        className="w-full px-4 py-3 bg-slate-900/50 border border-lumina-border rounded-xl focus:outline-none focus:ring-2 focus:ring-lumina-accent"
                      >
                        <option value="America/New_York">Eastern Time</option>
                        <option value="America/Chicago">Central Time</option>
                        <option value="America/Denver">Mountain Time</option>
                        <option value="America/Los_Angeles">Pacific Time</option>
                        <option value="UTC">UTC</option>
                        <option value="Europe/London">London</option>
                        <option value="Europe/Paris">Paris</option>
                        <option value="Asia/Tokyo">Tokyo</option>
                      </select>
                    </div>
                  </div>
                </GlassCard>

                <GlassCard className="p-6">
                  <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
                    <Palette className="w-5 h-5 text-lumina-accent" />
                    Avatar
                  </h2>
                  <div className="flex items-center gap-6">
                    <div className="w-24 h-24 rounded-full bg-gradient-to-br from-lumina-accent to-purple-500 flex items-center justify-center text-3xl font-bold">
                      {profile.name.split(' ').map(n => n[0]).join('')}
                    </div>
                    <div className="space-y-3">
                      <button className="px-4 py-2 bg-lumina-accent/20 hover:bg-lumina-accent/30 text-lumina-accent rounded-xl transition-all">
                        Change Avatar
                      </button>
                      <p className="text-sm text-slate-400">
                        Supported formats: JPG, PNG, GIF (max 2MB)
                      </p>
                    </div>
                  </div>
                </GlassCard>
              </>
            )}

            {/* API Tab */}
            {activeTab === 'api' && (
              <>
                <GlassCard className="p-6">
                  <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
                    <Key className="w-5 h-5 text-lumina-accent" />
                    API Keys
                  </h2>
                  <div className="space-y-6">
                    <div className="space-y-2">
                      <label className="text-sm text-slate-400">Live API Key</label>
                      <div className="flex gap-3">
                        <input
                          type="password"
                          value={apiKey}
                          readOnly
                          className="flex-1 px-4 py-3 bg-slate-900/50 border border-lumina-border rounded-xl font-mono text-sm"
                        />
                        <button className="px-4 py-2 bg-slate-800 hover:bg-slate-700 rounded-xl transition-all">
                          Copy
                        </button>
                        <button className="px-4 py-2 bg-slate-800 hover:bg-slate-700 rounded-xl transition-all">
                          Regenerate
                        </button>
                      </div>
                      <p className="text-sm text-slate-500">
                        Keep this key secure. Never share it in client-side code.
                      </p>
                    </div>

                    <div className="space-y-2">
                      <label className="text-sm text-slate-400">Webhook URL</label>
                      <input
                        type="url"
                        value={webhookUrl}
                        onChange={(e) => setWebhookUrl(e.target.value)}
                        placeholder="https://your-app.com/webhooks/voiceforge"
                        className="w-full px-4 py-3 bg-slate-900/50 border border-lumina-border rounded-xl focus:outline-none focus:ring-2 focus:ring-lumina-accent"
                      />
                      <p className="text-sm text-slate-500">
                        Receive real-time transcription events at this URL
                      </p>
                    </div>
                  </div>
                </GlassCard>

                <GlassCard className="p-6">
                  <h2 className="text-xl font-semibold mb-4">API Usage</h2>
                  <div className="grid grid-cols-3 gap-4">
                    <div className="p-4 bg-slate-900/50 rounded-xl">
                      <div className="text-2xl font-bold text-lumina-accent">12,450</div>
                      <div className="text-sm text-slate-400">Requests this month</div>
                    </div>
                    <div className="p-4 bg-slate-900/50 rounded-xl">
                      <div className="text-2xl font-bold text-lumina-accent">98.2%</div>
                      <div className="text-sm text-slate-400">Success rate</div>
                    </div>
                    <div className="p-4 bg-slate-900/50 rounded-xl">
                      <div className="text-2xl font-bold text-lumina-accent">142ms</div>
                      <div className="text-sm text-slate-400">Avg. response time</div>
                    </div>
                  </div>
                </GlassCard>
              </>
            )}

            {/* Preferences Tab */}
            {activeTab === 'preferences' && (
              <GlassCard className="p-6">
                <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
                  <Palette className="w-5 h-5 text-lumina-accent" />
                  Application Preferences
                </h2>
                <div className="space-y-6">
                  <div className="flex items-center justify-between p-4 bg-slate-900/50 rounded-xl">
                    <div>
                      <div className="font-semibold">Theme</div>
                      <div className="text-sm text-slate-400">Choose your preferred color scheme</div>
                    </div>
                    <select
                      value={preferences.theme}
                      onChange={(e) => setPreferences({...preferences, theme: e.target.value})}
                      className="px-4 py-2 bg-slate-800 border border-lumina-border rounded-xl"
                    >
                      <option value="dark">Dark</option>
                      <option value="light">Light</option>
                      <option value="system">System</option>
                    </select>
                  </div>

                  <div className="flex items-center justify-between p-4 bg-slate-900/50 rounded-xl">
                    <div className="flex items-center gap-3">
                      <Globe className="w-5 h-5 text-slate-400" />
                      <div>
                        <div className="font-semibold">Language</div>
                        <div className="text-sm text-slate-400">Default language for transcriptions</div>
                      </div>
                    </div>
                    <select
                      value={preferences.language}
                      onChange={(e) => setPreferences({...preferences, language: e.target.value})}
                      className="px-4 py-2 bg-slate-800 border border-lumina-border rounded-xl"
                    >
                      <option value="en-US">English (US)</option>
                      <option value="en-GB">English (UK)</option>
                      <option value="es-ES">Spanish</option>
                      <option value="fr-FR">French</option>
                      <option value="de-DE">German</option>
                      <option value="ja-JP">Japanese</option>
                    </select>
                  </div>

                  <div className="flex items-center justify-between p-4 bg-slate-900/50 rounded-xl">
                    <div>
                      <div className="font-semibold">Auto-save Transcripts</div>
                      <div className="text-sm text-slate-400">Automatically save transcripts to history</div>
                    </div>
                    <label className="relative inline-flex items-center cursor-pointer">
                      <input
                        type="checkbox"
                        checked={preferences.autoSave}
                        onChange={(e) => setPreferences({...preferences, autoSave: e.target.checked})}
                        className="sr-only peer"
                      />
                      <div className="w-11 h-6 bg-slate-700 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-lumina-accent"></div>
                    </label>
                  </div>
                </div>
              </GlassCard>
            )}

            {/* Models Tab */}
            {activeTab === 'models' && (
              <GlassCard className="p-6">
                <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
                  <Cpu className="w-5 h-5 text-lumina-accent" />
                  AI Model Preferences
                </h2>
                <div className="space-y-6">
                  <div className="space-y-2">
                    <label className="text-sm text-slate-400">Speech-to-Text Model</label>
                    <select
                      value={modelPrefs.sttModel}
                      onChange={(e) => setModelPrefs({...modelPrefs, sttModel: e.target.value})}
                      className="w-full px-4 py-3 bg-slate-900/50 border border-lumina-border rounded-xl focus:outline-none focus:ring-2 focus:ring-lumina-accent"
                    >
                      <option value="whisper-tiny">Whisper Tiny (Fastest)</option>
                      <option value="whisper-base">Whisper Base</option>
                      <option value="whisper-small">Whisper Small</option>
                      <option value="whisper-medium">Whisper Medium</option>
                      <option value="whisper-large-v3">Whisper Large v3 (Most Accurate)</option>
                    </select>
                    <p className="text-sm text-slate-500">
                      Larger models are more accurate but slower
                    </p>
                  </div>

                  <div className="space-y-2">
                    <label className="text-sm text-slate-400">TTS Voice</label>
                    <select
                      value={modelPrefs.ttsVoice}
                      onChange={(e) => setModelPrefs({...modelPrefs, ttsVoice: e.target.value})}
                      className="w-full px-4 py-3 bg-slate-900/50 border border-lumina-border rounded-xl focus:outline-none focus:ring-2 focus:ring-lumina-accent"
                    >
                      <option value="en-US-Aria">Aria (Female)</option>
                      <option value="en-US-Davis">Davis (Male)</option>
                      <option value="en-US-Nancy">Nancy (Female)</option>
                      <option value="en-US-Tony">Tony (Male)</option>
                    </select>
                  </div>

                  <div className="space-y-2">
                    <label className="text-sm text-slate-400">Quality vs Speed</label>
                    <div className="flex gap-4">
                      {['fast', 'balanced', 'high'].map((quality) => (
                        <button
                          key={quality}
                          onClick={() => setModelPrefs({...modelPrefs, quality})}
                          className={`flex-1 py-3 rounded-xl border transition-all capitalize ${
                            modelPrefs.quality === quality
                              ? 'border-lumina-accent bg-lumina-accent/20 text-lumina-accent'
                              : 'border-lumina-border bg-slate-900/50 text-slate-400 hover:bg-slate-800'
                          }`}
                        >
                          {quality}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div className="space-y-2">
                    <label className="text-sm text-slate-400">Hardware Acceleration</label>
                    <select
                      value={modelPrefs.hardware}
                      onChange={(e) => setModelPrefs({...modelPrefs, hardware: e.target.value})}
                      className="w-full px-4 py-3 bg-slate-900/50 border border-lumina-border rounded-xl focus:outline-none focus:ring-2 focus:ring-lumina-accent"
                    >
                      <option value="auto">Auto-detect (Recommended)</option>
                      <option value="cpu">CPU Only</option>
                      <option value="cuda">NVIDIA CUDA</option>
                      <option value="mps">Apple Silicon (MPS)</option>
                    </select>
                  </div>
                </div>
              </GlassCard>
            )}

            {/* Notifications Tab */}
            {activeTab === 'notifications' && (
              <GlassCard className="p-6">
                <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
                  <Bell className="w-5 h-5 text-lumina-accent" />
                  Notification Preferences
                </h2>
                <div className="space-y-4">
                  {[
                    { key: 'emailNotifications', label: 'Email Notifications', desc: 'Receive updates about your transcriptions via email' },
                    { key: 'pushNotifications', label: 'Push Notifications', desc: 'Get browser notifications when transcriptions complete' },
                    { key: 'weeklyDigest', label: 'Weekly Digest', desc: 'Summary of your weekly activity' },
                    { key: 'marketingEmails', label: 'Product Updates', desc: 'News about new features and improvements' },
                  ].map((item) => (
                    <div key={item.key} className="flex items-center justify-between p-4 bg-slate-900/50 rounded-xl">
                      <div>
                        <div className="font-semibold">{item.label}</div>
                        <div className="text-sm text-slate-400">{item.desc}</div>
                      </div>
                      <label className="relative inline-flex items-center cursor-pointer">
                        <input
                          type="checkbox"
                          checked={preferences[item.key as keyof typeof preferences] || false}
                          onChange={(e) => setPreferences({...preferences, [item.key]: e.target.checked})}
                          className="sr-only peer"
                        />
                        <div className="w-11 h-6 bg-slate-700 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-lumina-accent"></div>
                      </label>
                    </div>
                  ))}
                </div>
              </GlassCard>
            )}

            {/* Security Tab */}
            {activeTab === 'security' && (
              <>
                <GlassCard className="p-6">
                  <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
                    <Shield className="w-5 h-5 text-lumina-accent" />
                    Security Settings
                  </h2>
                  <div className="space-y-6">
                    <div className="flex items-center justify-between p-4 bg-slate-900/50 rounded-xl">
                      <div>
                        <div className="font-semibold">Two-Factor Authentication</div>
                        <div className="text-sm text-slate-400">Add an extra layer of security</div>
                      </div>
                      <button className="px-4 py-2 bg-lumina-accent/20 hover:bg-lumina-accent/30 text-lumina-accent rounded-xl transition-all">
                        Enable 2FA
                      </button>
                    </div>

                    <div className="flex items-center justify-between p-4 bg-slate-900/50 rounded-xl">
                      <div>
                        <div className="font-semibold">Voice Biometric Login</div>
                        <div className="text-sm text-slate-400">Use your voice to authenticate</div>
                      </div>
                      <button className="px-4 py-2 bg-lumina-accent/20 hover:bg-lumina-accent/30 text-lumina-accent rounded-xl transition-all">
                        Setup
                      </button>
                    </div>

                    <div className="flex items-center justify-between p-4 bg-slate-900/50 rounded-xl">
                      <div>
                        <div className="font-semibold">Active Sessions</div>
                        <div className="text-sm text-slate-400">Manage your logged-in devices</div>
                      </div>
                      <button className="px-4 py-2 bg-slate-800 hover:bg-slate-700 rounded-xl transition-all">
                        View 2 sessions
                      </button>
                    </div>
                  </div>
                </GlassCard>

                <GlassCard className="p-6 border-red-500/30">
                  <h2 className="text-xl font-semibold mb-4 text-red-400">Danger Zone</h2>
                  <div className="space-y-4">
                    <div className="flex items-center justify-between p-4 bg-red-500/10 rounded-xl">
                      <div>
                        <div className="font-semibold text-red-400">Delete Account</div>
                        <div className="text-sm text-slate-400">Permanently delete your account and all data</div>
                      </div>
                      <button className="px-4 py-2 bg-red-500/20 hover:bg-red-500/30 text-red-400 rounded-xl transition-all">
                        Delete
                      </button>
                    </div>
                  </div>
                </GlassCard>
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default SettingsPage;
