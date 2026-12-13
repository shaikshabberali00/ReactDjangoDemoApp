import React, { useCallback, useEffect, useState } from 'react';

async function call(path, options) {
  const res = await fetch(`/api${path}`, { headers: { 'Content-Type': 'application/json' }, ...options });
  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok) throw new Error((data && data.error) || `Request failed (${res.status})`);
  return data;
}

export default function App() {
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [search, setSearch] = useState('');
  const [name, setName] = useState('');
  const [price, setPrice] = useState('');
  const [error, setError] = useState('');
  const [online, setOnline] = useState(null);

  const load = useCallback(async () => {
    try {
      const d = await call(`/products?limit=50&search=${encodeURIComponent(search)}`);
      setItems(d.items); setTotal(d.total); setError('');
    } catch (e) { setError(e.message); }
  }, [search]);

  useEffect(() => { call('/health').then(() => setOnline(true)).catch(() => setOnline(false)); }, []);
  useEffect(() => { load(); }, [load]);

  async function add(e) {
    e.preventDefault();
    try {
      await call('/products', { method: 'POST', body: JSON.stringify({ name, price: Number(price) }) });
      setName(''); setPrice(''); load();
    } catch (err) { setError(err.message); }
  }
  async function remove(id) {
    try { await call(`/products/${id}`, { method: 'DELETE' }); load(); } catch (err) { setError(err.message); }
  }

  return (
    <main>
      <h1>Products <span className={`dot ${online ? 'on' : 'off'}`} title={online ? 'API online' : 'API offline'} /></h1>
      <p className="muted">{online === false ? 'The Django API is not running. Start it on port 8000.' : `${total} products from the Django API`}</p>
      {error && <p className="error">{error}</p>}
      <input placeholder="Search…" value={search} onChange={(e) => setSearch(e.target.value)} />
      <form onSubmit={add}>
        <input required placeholder="Name" value={name} onChange={(e) => setName(e.target.value)} />
        <input required type="number" min="0" step="0.01" placeholder="Price" value={price} onChange={(e) => setPrice(e.target.value)} />
        <button>Add</button>
      </form>
      <ul>
        {items.map((p) => (
          <li key={p.id}><span>{p.name}</span><b>${p.price.toFixed(2)}</b><button className="x" onClick={() => remove(p.id)} aria-label={`Delete ${p.name}`}>×</button></li>
        ))}
      </ul>
    </main>
  );
}
