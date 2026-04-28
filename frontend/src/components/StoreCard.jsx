export default function StoreCard({ result, isTop, index }) {
  return (
    <div
      className={`store-card ${isTop ? 'top-pick' : ''}`}
      id={`store-card-${index}`}
      style={{ animationDelay: `${index * 0.1}s` }}
    >
      {isTop && <span className="badge">🏆 Best Deal</span>}

      <div className="store-header">
        <div className="store-info">
          <span className="store-logo">{result.store_logo}</span>
          <div>
            <h3 className="store-name">{result.store_name}</h3>
            <span className="store-location">📍 {result.store_location}</span>
          </div>
        </div>
        <div className="offer-value-badge">
          <span className="offer-percent">{result.offer_value}%</span>
          <span className="offer-type">{result.offer_type}</span>
        </div>
      </div>

      <p className="offer-desc">{result.offer_description}</p>

      <div className="card-info">
        <div className="card-chip">
          <span
            className="card-dot"
            style={{ background: `#${result.card_color || '666'}` }}
          ></span>
          <span className="card-label">{result.card_name}</span>
        </div>
        <span className="min-spend">
          Min. SAR {result.min_spend?.toLocaleString()}
        </span>
      </div>

      {result.explanation && (
        <div className="explanation">
          <span className="explanation-icon">✨</span>
          <p>{result.explanation}</p>
        </div>
      )}
    </div>
  );
}
