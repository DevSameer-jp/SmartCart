import { useState } from 'react';
import { useVoice } from '../hooks/useVoice';

export default function SearchBar({ onSearch, loading }) {
  const [text, setText] = useState('');

  const { isListening, start, stop } = useVoice({
    onResult: (transcript) => {
      setText(transcript);
      onSearch(transcript);
    },
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    if (text.trim()) onSearch(text);
  };

  return (
    <form onSubmit={handleSubmit} className="search-bar" id="search-bar">
      <div className="search-input-wrapper">
        <span className="search-icon">🔍</span>
        <input
          id="search-input"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="e.g. I want to buy groceries..."
          disabled={loading}
        />
        <button
          type="button"
          id="mic-button"
          onClick={isListening ? stop : start}
          className={`mic-btn ${isListening ? 'active' : ''}`}
          title={isListening ? 'Stop listening' : 'Voice search'}
          disabled={loading}
        >
          {isListening ? (
            <span className="mic-pulse">🔴</span>
          ) : (
            '🎙️'
          )}
        </button>
      </div>
      <button
        type="submit"
        id="search-submit"
        className="submit-btn"
        disabled={loading || !text.trim()}
      >
        {loading ? (
          <span className="spinner"></span>
        ) : (
          'Find Deals'
        )}
      </button>
    </form>
  );
}
