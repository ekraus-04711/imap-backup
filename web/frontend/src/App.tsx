import ConfigEditor from './components/ConfigEditor';

function App() {
  return (
    <div className="min-h-screen bg-gray-900 text-white">
      <header className="bg-gray-800 p-4">
        <h1 className="text-3xl font-bold text-center">IMAP Backup Web UI</h1>
      </header>
      <main className="p-4">
        <ConfigEditor />
      </main>
    </div>
  );
}

export default App;
