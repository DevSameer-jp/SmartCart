import StoreCard from './StoreCard';

export default function ResultsList({ results, onSearch }) {
  if (results.length === 0) return null;

  return (
    <section className="results-section" id="results-section">
      <h2 className="results-title">
        <span className="results-icon">🎯</span>
        Top Deals For You
        <span className="results-count">{results.length} found</span>
      </h2>
      <div className="results-grid">
        {results.map((r, i) => (
          <StoreCard key={i} result={r} isTop={i === 0} index={i} onSearch={onSearch} />
        ))}
      </div>
    </section>
  );
}
