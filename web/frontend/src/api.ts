import axios from 'axios';

const apiClient = axios.create({
  baseURL: '/api', // This will be proxied by Vite in dev and served by FastAPI in prod
  headers: {
    'Content-Type': 'application/json',
  },
});

// --- Types ---
export interface Folder {
  name: string;
}

export interface Account {
  username: string;
  password?: string; // Password is write-only, not always present in GET
  local_path: string;
  folders: Folder[];
}

export interface Config {
  accounts: Account[];
}

export interface Job {
  job_id: string;
  status: string;
  result?: string;
  created_at: string;
  name: string;
}

// --- API Functions ---
export const getConfig = async (): Promise<Config> => {
  const response = await apiClient.get<Config>('/config');
  return response.data;
};

export const updateConfig = async (config: Config): Promise<void> => {
  await apiClient.put('/config', config);
};

export const startBackup = async (email: string): Promise<Job> => {
  const response = await apiClient.post<Job>('/jobs/backup', { email });
  return response.data;
};

export const getJobStatus = async (jobId: string): Promise<Job> => {
  const response = await apiClient.get<Job>(`/jobs/${jobId}`);
  return response.data;
};
