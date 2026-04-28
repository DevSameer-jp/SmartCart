import axios from 'axios';

const api = axios.create({ baseURL: 'http://localhost:8000/api' });

// ─── Recommendations ─────────────────────────────────────────────────────────

export const getRecommendations = (query, userId = 1) =>
  api.post('/recommend', { query, user_id: userId }).then(r => r.data);

// ─── Cards ───────────────────────────────────────────────────────────────────

export const getCards = () => api.get('/cards').then(r => r.data);
export const getCard = (id) => api.get(`/cards/${id}`).then(r => r.data);
export const createCard = (data) => api.post('/cards', data).then(r => r.data);
export const updateCard = (id, data) => api.put(`/cards/${id}`, data).then(r => r.data);
export const deleteCard = (id) => api.delete(`/cards/${id}`);

// ─── User Wallet ─────────────────────────────────────────────────────────────

export const getUserCards = (userId = 1) =>
  api.get('/user-cards', { params: { user_id: userId } }).then(r => r.data);
export const addCardToWallet = (cardId, userId = 1) =>
  api.post(`/user-cards/${cardId}`, null, { params: { user_id: userId } }).then(r => r.data);
export const removeCardFromWallet = (cardId, userId = 1) =>
  api.delete(`/user-cards/${cardId}`, { params: { user_id: userId } });

// ─── Stores ──────────────────────────────────────────────────────────────────

export const getStores = () => api.get('/stores').then(r => r.data);
export const getStore = (id) => api.get(`/stores/${id}`).then(r => r.data);
export const createStore = (data) => api.post('/stores', data).then(r => r.data);
export const updateStore = (id, data) => api.put(`/stores/${id}`, data).then(r => r.data);
export const deleteStore = (id) => api.delete(`/stores/${id}`);

// ─── Offers ──────────────────────────────────────────────────────────────────

export const getOffers = () => api.get('/offers').then(r => r.data);
export const getOffer = (id) => api.get(`/offers/${id}`).then(r => r.data);
export const createOffer = (data) => api.post('/offers', data).then(r => r.data);
export const updateOffer = (id, data) => api.put(`/offers/${id}`, data).then(r => r.data);
export const deleteOffer = (id) => api.delete(`/offers/${id}`);

export default api;
