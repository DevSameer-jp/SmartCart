export default function StoreCard({ result, isTop, index, onSearch }) {
  return (
    <div
      className={`store-card ${isTop ? 'top-pick' : ''} ${result.is_fallback ? 'fallback-card' : ''}`}
      id={`store-card-${index}`}
      style={{ animationDelay: `${index * 0.1}s` }}
    >
      {isTop && !result.is_fallback && <span className="badge">🏆 Best Deal</span>}

      <div className="store-header">
        <div className="store-info">
          <span className="store-logo">{result.store_logo}</span>
          <div>
            <h3 className="store-name">{result.store_name}</h3>
            <span className="store-location">📍 {result.store_location}</span>
          </div>
        </div>
        {result.offer_type !== 'none' && (
          <div className="offer-value-badge">
            <span className="offer-percent">{result.offer_value}%</span>
            <span className="offer-type">{result.offer_type}</span>
          </div>
        )}
      </div>

      {/* Distance badge */}
      {result.distance_km != null && (
        <span className="distance-badge">📍 {result.distance_km} km away</span>
      )}

      {/* Open now indicator */}
      {result.is_open !== null && result.is_open !== undefined && (
        <span className={result.is_open ? 'badge-open' : 'badge-closed'}>
          {result.is_open ? '🟢 Open now' : '🔴 Closed'}
        </span>
      )}

      <p className="offer-desc">{result.offer_description}</p>

      {/* Estimated saving — top card only */}
      {result.estimated_saving_pkr > 0 && (
        <div className="saving-badge">
          💰 Estimated saving: SAR {result.estimated_saving_pkr.toLocaleString()}
        </div>
      )}

      {result.card_name && result.offer_type !== 'none' && (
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
      )}

      {/* Fallback warning */}
      {result.is_fallback && result.fallback_note && result.fallback_note !== 'clarification_needed' && (
        <div className="fallback-note">⚠️ {result.fallback_note}</div>
      )}

      {/* Clarification prompt — when query was too vague */}
      {result.fallback_note === 'clarification_needed' && (
        <div className="clarification-prompt">
          <p>🛍️ What kind of shopping?</p>
          <div className="clarification-buttons">
            {['Grocery', 'Fashion', 'Electronics', 'Pharmacy', 'Food', 'Beauty'].map(cat => (
              <button key={cat} onClick={() => onSearch && onSearch(cat)}>{cat}</button>
            ))}
          </div>
        </div>
      )}

      {/* Nearby alternative — shown only when no offer at current store */}
      {result.backup_store_name && (
        <div className="nearby-alt">
          <strong>Nearby alternative with offers:</strong>{' '}
          {result.backup_store_logo} {result.backup_store_name}
          {result.backup_store_distance_km != null && ` · ${result.backup_store_distance_km} km`}
        </div>
      )}

      {result.explanation && (
        <div className="explanation">
          <span className="explanation-icon">✨</span>
          <p>{result.explanation}</p>
        </div>
      )}
    </div>
  );
}
