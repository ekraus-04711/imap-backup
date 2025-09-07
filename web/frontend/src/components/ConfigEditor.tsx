import React, { useState, useEffect } from 'react';
import { getConfig, updateConfig, Config, Account } from '../api';

const ConfigEditor: React.FC = () => {
  const [config, setConfig] = useState<Config | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchConfig();
  }, []);

  const fetchConfig = async () => {
    try {
      setIsLoading(true);
      const data = await getConfig();
      setConfig(data);
      setError(null);
    } catch (err) {
      setError('Failed to fetch configuration.');
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSave = async () => {
    if (!config) return;
    try {
      await updateConfig(config);
      alert('Configuration saved successfully!');
    } catch (err) {
      alert('Failed to save configuration.');
      console.error(err);
    }
  };

  const handleAccountChange = (index: number, field: keyof Account, value: string) => {
    if (!config) return;
    const newAccounts = [...config.accounts];
    // This is a simplified handler. A real implementation would need to handle nested objects.
    (newAccounts[index] as any)[field] = value;
    setConfig({ ...config, accounts: newAccounts });
  };

  if (isLoading) {
    return <div className="text-center p-4">Loading configuration...</div>;
  }

  if (error) {
    return <div className="text-center p-4 text-red-500">{error}</div>;
  }

  return (
    <div className="container mx-auto p-4">
      <h2 className="text-2xl font-bold mb-4">Configuration</h2>
      <div className="space-y-4">
        {config?.accounts.map((account, index) => (
          <div key={index} className="bg-gray-800 p-4 rounded-lg">
            <h3 className="text-xl mb-2">{account.username}</h3>
            <div>
              <label className="block mb-1">Username:</label>
              <input
                type="text"
                value={account.username}
                onChange={(e) => handleAccountChange(index, 'username', e.target.value)}
                className="w-full p-2 bg-gray-700 rounded"
              />
            </div>
            <div className="mt-2">
              <label className="block mb-1">Password:</label>
              <input
                type="password"
                placeholder="Enter new password to update"
                onChange={(e) => handleAccountChange(index, 'password', e.target.value)}
                className="w-full p-2 bg-gray-700 rounded"
              />
            </div>
            <div className="mt-2">
              <label className="block mb-1">Backup Path:</label>
              <input
                type="text"
                value={account.local_path}
                onChange={(e) => handleAccountChange(index, 'local_path', e.target.value)}
                className="w-full p-2 bg-gray-700 rounded"
              />
            </div>
          </div>
        ))}
      </div>
      <button
        onClick={handleSave}
        className="mt-4 px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg font-bold"
      >
        Save Configuration
      </button>
    </div>
  );
};

export default ConfigEditor;
