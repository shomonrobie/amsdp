/* Staff login.
 *
 * This page used to live at `/` in the AMSDP application. The public website
 * now owns `/public/*`, so the staff entry point is kept at `/login` and `/`
 * redirects here without changing the authentication workflow.
 * Milestone 5: Modernised to idiomatic React state, eliminating direct DOM manipulation.
 */
import React, { useState } from 'react';
import { t, getLocale, setLocale } from '../lib/i18n';
import Button from '../components/ui/Button';

export default function Login() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const r = await fetch('/api/v1/staff/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: username.trim(), password }),
      });
      if (!r.ok) {
        setError(t('homeF'));
        setLoading(false);
        return;
      }
      const d = await r.json();
      sessionStorage.setItem('amsdp_token', d.token);
      sessionStorage.setItem('amsdp_user', JSON.stringify(d.user));
      sessionStorage.removeItem('amsdp_branch');
      window.location.href = '/dashboard';
    } catch (err) {
      setError(t('homeC'));
      setLoading(false);
    }
  };

  const toggleLang = (e) => {
    e.preventDefault();
    setLocale(getLocale() === 'bn' ? 'en' : 'bn');
    window.location.reload();
  };

  return (
    <div
      className="card"
      style={{
        maxWidth: '400px',
        margin: '4rem auto',
        padding: '2rem',
        borderRadius: '8px',
        boxShadow: 'var(--shadow-md, 0 4px 12px rgba(0,0,0,0.1))',
        background: 'var(--card, #fff)',
        color: 'var(--card-foreground, #333)',
      }}
    >
      <h1 style={{ color: 'var(--primary, #1a5c7a)', textAlign: 'center', fontSize: '1.5rem', marginBottom: '0.25rem' }}>
        {t('homeN')}
      </h1>
      <h2 style={{ fontSize: '0.9rem', color: 'var(--muted-foreground, #666)', textAlign: 'center', marginBottom: '1.5rem' }}>
        {t('homeS')}
      </h2>

      {error && (
        <div className="error" role="alert" style={{ marginBottom: '1rem' }}>
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
        <div>
          <label htmlFor="lu" style={{ display: 'block', fontWeight: 600, fontSize: '0.85rem', marginBottom: '0.25rem' }}>
            {t('homeU')}
          </label>
          <input
            id="lu"
            type="text"
            required
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            disabled={loading}
            style={{ width: '100%', padding: '0.55rem', border:'1px solid #767676', borderRadius: '4px', fontSize: '1rem', background: 'var(--card, #fff)', color: 'inherit' }}
          />
        </div>

        <div>
          <label htmlFor="lp" style={{ display: 'block', fontWeight: 600, fontSize: '0.85rem', marginBottom: '0.25rem' }}>
            {t('homeP')}
          </label>
          <input
            id="lp"
            type="password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            disabled={loading}
            style={{ width: '100%', padding: '0.55rem', border:'1px solid #767676', borderRadius: '4px', fontSize: '1rem', background: 'var(--card, #fff)', color: 'inherit' }}
          />
        </div>

        <div style={{ marginTop: '0.5rem' }}>
          <Button type="submit" variant="primary" block loading={loading}>
            {t('homeL')}
          </Button>
        </div>
      </form>

      <div style={{ marginTop: '1.5rem', textAlign: 'center' }}>
        <a href="#" onClick={toggleLang} style={{ color: 'var(--primary, #1a5c7a)', fontWeight: 600, fontSize: '0.9rem' }}>
          {t('homeT')}
        </a>
      </div>

      <div style={{ marginTop: '0.75rem', fontSize: '0.75rem', color:'var(--muted-foreground)', textAlign: 'center' }}>
        {t('loginDemoHint')}
      </div>
    </div>
  );
}
