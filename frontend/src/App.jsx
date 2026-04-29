import { useState } from 'react';
import SearchBar from './components/SearchBar';
import ResultsList from './components/ResultsList';
import CardWallet from './components/CardWallet';
import { getRecommendations } from './services/api';

export default function App() {
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [searched, setSearched] = useState(false);

  const handleSearch = async (query) => {
    setLoading(true);
    setError(null);
    setResults([]);
    setSearched(true);
    try {
      const data = await getRecommendations(query);
      setResults(data);
    } catch (e) {
      setError('Could not fetch recommendations. Is the backend running?');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app" id="app">
      {/* Ambient background orbs */}
      <div className="bg-orb bg-orb-1"></div>
      <div className="bg-orb bg-orb-2"></div>
      <div className="bg-orb bg-orb-3"></div>

      <header className="app-header" id="app-header">
        <div className="logo-group">
          <span className="logo-icon">🛒</span>
          <div>
            <h1>SmartCart</h1>
            <p className="tagline">AI-Powered Discount Shopping Assistant</p>
          </div>
        </div>
        <span className="region-badge">🇸🇦 Saudi Arabia</span>
      </header>

      <main className="app-main">
        <div className="content-area">
          <section className="search-section" id="search-section">
            <h2 className="search-heading">
              What do you want to buy?
            </h2>
            <p className="search-subtitle">
              Tell me what you're shopping for — I'll find the best card deal for you.
            </p>
            <SearchBar onSearch={handleSearch} loading={loading} />
          </section>

          {error && (
            <div className="error-banner" id="error-banner">
              <span>⚠️</span> {error}
            </div>
          )}

          {loading && (
            <div className="loading-state" id="loading-state">
              <div className="loading-spinner"></div>
              <p>Finding the best deals for your cards...</p>
            </div>
          )}

          {!loading && searched && results.length === 0 && !error && (
            <div className="empty-state" id="empty-state">
              <span className="empty-icon">🔎</span>
              <p>No matching deals found. Try a different category!</p>
            </div>
          )}

          <ResultsList results={results} onSearch={handleSearch} />
        </div>

        <CardWallet />
      </main>

      <footer className="app-footer">
        <p>SmartCart v1.0 — Built with ❤️ for Saudi shoppers</p>
      </footer>
    </div>
  );
}
