import { 
  Settings as SettingsIcon, Database, Bell, Shield, 
  Key, User, Monitor, Zap, Loader2, Check
} from "lucide-react";
import { useState, useEffect } from "react";
import api from "../services/api";

export function Settings({ dbType = 'mysql' }) {
  const [activeTab, setActiveTab] = useState("general");
  
  // General details from localStorage
  const [displayName, setDisplayName] = useState(() => localStorage.getItem("displayName") || "Sarah Jenkins");
  const [displayEmail, setDisplayEmail] = useState(() => localStorage.getItem("displayEmail") || "sarah.j@example.com");
  
  // Database details fetched dynamically
  const [dbConfig, setDbConfig] = useState(null);
  const [isLoadingDb, setIsLoadingDb] = useState(false);
  const [dbError, setDbError] = useState(null);
  
  // UI Success indicator
  const [showSavedToast, setShowSavedToast] = useState(false);

  useEffect(() => {
    let active = true;
    async function fetchDbConfig() {
      try {
        setIsLoadingDb(true);
        setDbError(null);
        const config = await api.getDatabaseConfig(dbType);
        if (active) {
          setDbConfig(config);
        }
      } catch (err) {
        console.error("Failed to fetch database connection configuration:", err);
        if (active) {
          setDbError("Could not retrieve active database connection settings.");
        }
      } finally {
        if (active) {
          setIsLoadingDb(false);
        }
      }
    }

    if (activeTab === "database") {
      fetchDbConfig();
    }

    return () => {
      active = false;
    };
  }, [dbType, activeTab]);

  const tabs = [
    { id: "general", label: "General", icon: SettingsIcon },
    { id: "database", label: "Database", icon: Database },
    { id: "notifications", label: "Notifications", icon: Bell },
    { id: "security", label: "Security", icon: Shield },
  ];

  const handleSaveChanges = () => {
    localStorage.setItem("displayName", displayName);
    localStorage.setItem("displayEmail", displayEmail);
    setShowSavedToast(true);
    setTimeout(() => setShowSavedToast(false), 3000);
  };

  const handleTestConnection = async () => {
    try {
      alert(`Testing connection to ${dbType}...`);
      const response = await api.getDatabaseSchema(dbType);
      if (response) {
        alert("Connection successful! Tables found: " + Object.keys(response.schema || {}).join(", "));
      }
    } catch (err) {
      alert("Connection failed: " + (err.response?.data?.detail || err.message));
    }
  };

  return (
    <div className="flex gap-6 h-[calc(100vh-10rem)] relative">
      
      {/* Toast Notification */}
      {showSavedToast && (
        <div className="absolute top-4 right-4 bg-emerald-500 text-white px-4 py-3 rounded-xl shadow-lg flex items-center gap-2 z-50 animate-in fade-in slide-in-from-top-4">
          <Check className="w-5 h-5" />
          <span className="font-semibold text-sm">Settings saved successfully!</span>
        </div>
      )}

      {/* Settings Navigation */}
      <div className="w-64 flex-shrink-0">
        <nav className="space-y-1">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${
                  isActive 
                    ? "bg-indigo-500/10 text-indigo-400 font-medium" 
                    : "text-gray-400 hover:text-gray-200 hover:bg-gray-800/50"
                }`}
              >
                <Icon className={`w-5 h-5 ${isActive ? "text-indigo-400" : "text-gray-500"}`} />
                {tab.label}
              </button>
            );
          })}
        </nav>
      </div>

      {/* Settings Content */}
      <div className="flex-1 glass-panel rounded-2xl border border-gray-800 p-8 overflow-y-auto">
        <div className="animate-in fade-in slide-in-from-bottom-4 duration-500">
          
          {activeTab === "general" && (
            <div className="space-y-8">
              <div>
                <h3 className="text-xl font-bold flex items-center gap-2 mb-1">
                  <User className="w-6 h-6 text-indigo-400" />
                  Account Settings
                </h3>
                <p className="text-sm text-gray-400 mb-6">Manage your account details and preferences.</p>
                
                <div className="grid gap-6 max-w-2xl">
                  <div className="space-y-2">
                    <label className="text-sm font-medium text-gray-300">Display Name</label>
                    <input 
                      type="text" 
                      value={displayName} 
                      onChange={(e) => setDisplayName(e.target.value)}
                      className="input-field" 
                    />
                  </div>
                  <div className="space-y-2">
                    <label className="text-sm font-medium text-gray-300">Email Address</label>
                    <input 
                      type="email" 
                      value={displayEmail} 
                      onChange={(e) => setDisplayEmail(e.target.value)}
                      className="input-field" 
                    />
                  </div>
                </div>
              </div>

              <div className="pt-8 border-t border-gray-800">
                <h3 className="text-xl font-bold flex items-center gap-2 mb-1">
                  <Monitor className="w-6 h-6 text-indigo-400" />
                  Appearance
                </h3>
                <p className="text-sm text-gray-400 mb-6">Customize how the application looks on your device.</p>
                
                <div className="flex gap-4">
                  <button className="flex-1 p-4 rounded-xl border-2 border-indigo-500 bg-gray-900 flex flex-col items-center gap-2">
                    <div className="w-full h-24 bg-[#0f1115] rounded-lg border border-gray-800 flex items-center justify-center">
                      <div className="w-1/2 h-1/2 bg-gray-800 rounded"></div>
                    </div>
                    <span className="font-medium text-indigo-400">Dark Mode</span>
                  </button>
                  <button className="flex-1 p-4 rounded-xl border-2 border-transparent bg-gray-800/50 hover:bg-gray-800 flex flex-col items-center gap-2 opacity-50 cursor-not-allowed" disabled>
                    <div className="w-full h-24 bg-gray-100 rounded-lg border border-gray-300 flex items-center justify-center">
                      <div className="w-1/2 h-1/2 bg-white rounded shadow-sm"></div>
                    </div>
                    <span className="font-medium text-gray-400">Light Mode (Coming Soon)</span>
                  </button>
                </div>
              </div>
            </div>
          )}

          {activeTab === "database" && (
            <div className="space-y-8">
              <div>
                <h3 className="text-xl font-bold flex items-center gap-2 mb-1">
                  <Database className="w-6 h-6 text-indigo-400" />
                  Connection Settings
                </h3>
                <p className="text-sm text-gray-400 mb-6">Manage your active database connections.</p>
                
                {isLoadingDb ? (
                  <div className="flex items-center justify-center py-12 text-gray-500">
                    <Loader2 className="w-8 h-8 animate-spin text-indigo-500 mr-2" />
                    <span>Loading details from database...</span>
                  </div>
                ) : dbError ? (
                  <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 flex items-center gap-3">
                    <AlertCircle className="w-5 h-5 text-red-500" />
                    <p className="text-sm font-medium">{dbError}</p>
                  </div>
                ) : dbConfig ? (
                  <div className="bg-gray-900/50 p-6 rounded-xl border border-gray-800 animate-in fade-in duration-300">
                    <div className="flex justify-between items-center mb-6">
                      <div className="flex items-center gap-3">
                        <div className={`w-3 h-3 rounded-full shadow-[0_0_10px_rgba(16,185,129,0.5)] ${
                          dbConfig.status === 'Connected' ? 'bg-emerald-500' : 'bg-red-500'
                        }`}></div>
                        <h4 className="font-semibold text-lg capitalize">{dbType} Configuration</h4>
                      </div>
                      <span className={`px-3 py-1 rounded border text-xs font-medium ${
                        dbConfig.status === 'Connected' 
                          ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20' 
                          : 'bg-red-500/10 text-red-400 border-red-500/20'
                      }`}>
                        {dbConfig.status}
                      </span>
                    </div>
                    
                    <div className="grid grid-cols-2 gap-4 text-sm">
                      <div className="space-y-1">
                        <span className="text-gray-500">Host</span>
                        <p className="font-mono text-gray-200">{dbConfig.host}</p>
                      </div>
                      <div className="space-y-1">
                        <span className="text-gray-500">Port</span>
                        <p className="font-mono text-gray-200">{dbConfig.port}</p>
                      </div>
                      <div className="space-y-1">
                        <span className="text-gray-500">Database Name</span>
                        <p className="font-mono text-gray-200">{dbConfig.database}</p>
                      </div>
                      <div className="space-y-1">
                        <span className="text-gray-500">User</span>
                        <p className="font-mono text-gray-200">{dbConfig.user}</p>
                      </div>
                    </div>
                    
                    <div className="mt-6 pt-6 border-t border-gray-800 flex gap-3">
                      <button onClick={handleTestConnection} className="btn-secondary text-sm">Test Connection</button>
                    </div>
                  </div>
                ) : null}
              </div>
              
              <div className="pt-8 border-t border-gray-800">
                <h3 className="text-xl font-bold flex items-center gap-2 mb-1">
                  <Zap className="w-6 h-6 text-indigo-400" />
                  Query Preferences
                </h3>
                <div className="space-y-4 mt-6">
                  <div className="flex items-center justify-between p-4 bg-gray-900/30 rounded-lg border border-gray-800">
                    <div>
                      <h4 className="font-medium text-gray-200">Auto-Optimization</h4>
                      <p className="text-xs text-gray-500">Automatically suggest index improvements for slow queries.</p>
                    </div>
                    <div className="w-12 h-6 bg-indigo-600 rounded-full relative cursor-pointer">
                      <div className="absolute right-1 top-1 w-4 h-4 bg-white rounded-full"></div>
                    </div>
                  </div>
                  <div className="flex items-center justify-between p-4 bg-gray-900/30 rounded-lg border border-gray-800">
                    <div>
                      <h4 className="font-medium text-gray-200">Strict Mode</h4>
                      <p className="text-xs text-gray-500">Prevent queries that might perform full table scans.</p>
                    </div>
                    <div className="w-12 h-6 bg-gray-700 rounded-full relative cursor-pointer">
                      <div className="absolute left-1 top-1 w-4 h-4 bg-gray-400 rounded-full"></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {(activeTab === "notifications" || activeTab === "security") && (
            <div className="flex flex-col items-center justify-center h-64 text-gray-500">
              <Key className="w-12 h-12 mb-4 opacity-20" />
              <p>This section is currently under development.</p>
            </div>
          )}
          
          <div className="mt-8 pt-8 border-t border-gray-800 flex justify-end">
            <button onClick={handleSaveChanges} className="btn-primary">Save Changes</button>
          </div>
        </div>
      </div>
    </div>
  );
}
