import { useEffect, useState } from 'react';
import { getUserCards, getCards, addCardToWallet, removeCardFromWallet } from '../services/api';

export default function CardWallet() {
  const [walletCards, setWalletCards] = useState([]);
  const [allCards, setAllCards] = useState([]);
  const [showAdd, setShowAdd] = useState(false);
  const [loading, setLoading] = useState(true);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [wallet, cards] = await Promise.all([getUserCards(), getCards()]);
      setWalletCards(wallet);
      setAllCards(cards);
    } catch (err) {
      console.error('Failed to load cards:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const walletCardIds = walletCards.map((wc) => wc.card_id);
  const availableCards = allCards.filter((c) => !walletCardIds.includes(c.id));

  const handleAdd = async (cardId) => {
    try {
      await addCardToWallet(cardId);
      await fetchData();
    } catch (err) {
      console.error('Failed to add card:', err);
    }
  };

  const handleRemove = async (cardId) => {
    try {
      await removeCardFromWallet(cardId);
      await fetchData();
    } catch (err) {
      console.error('Failed to remove card:', err);
    }
  };

  return (
    <aside className="card-wallet" id="card-wallet">
      <div className="wallet-header">
        <h2>
          <span className="wallet-icon">💳</span>
          My Cards
        </h2>
        {availableCards.length > 0 && (
          <button
            className="add-card-toggle"
            id="add-card-toggle"
            onClick={() => setShowAdd(!showAdd)}
            title="Add a card"
          >
            {showAdd ? '✕' : '+'}
          </button>
        )}
      </div>

      {loading ? (
        <div className="wallet-loading">Loading cards...</div>
      ) : (
        <>
          {/* Add Card Dropdown */}
          {showAdd && availableCards.length > 0 && (
            <div className="add-card-list" id="add-card-list">
              <p className="add-card-hint">Tap to add to wallet</p>
              {availableCards.map((card) => (
                <button
                  key={card.id}
                  className="add-card-item"
                  onClick={() => handleAdd(card.id)}
                >
                  <span
                    className="card-color-bar"
                    style={{ background: `#${card.color_hex || '666'}` }}
                  ></span>
                  <div className="add-card-info">
                    <span className="add-card-name">{card.name}</span>
                    <span className="add-card-bank">{card.bank}</span>
                  </div>
                  <span className="add-icon">＋</span>
                </button>
              ))}
            </div>
          )}

          {/* Wallet Cards */}
          <div className="wallet-cards">
            {walletCards.length === 0 ? (
              <p className="wallet-empty">No cards in your wallet yet.</p>
            ) : (
              walletCards.map((wc) => (
                <div
                  key={wc.id}
                  className="wallet-card"
                  id={`wallet-card-${wc.card_id}`}
                  style={{
                    borderLeftColor: `#${wc.card?.color_hex || '666'}`,
                  }}
                >
                  <div className="wallet-card-body">
                    <span className="wallet-card-name">
                      {wc.card?.name || 'Unknown Card'}
                    </span>
                    <span className="wallet-card-meta">
                      {wc.card?.bank} · {wc.card?.network} · {wc.card?.card_type}
                    </span>
                  </div>
                  <button
                    className="remove-card-btn"
                    onClick={() => handleRemove(wc.card_id)}
                    title="Remove from wallet"
                  >
                    ✕
                  </button>
                </div>
              ))
            )}
          </div>
        </>
      )}
    </aside>
  );
}
