import React from 'react';

const Layout = ({ children, currentSource, onSourceChange }) => {
    const sources = [
        { id: 'soliq_uz_data', label: 'Soliq News' },
        { id: 'norma_uz_data', label: 'Norma Updates' },
    ];

    return (
        <div className="container">
            <header style={{ marginBottom: '3rem', marginTop: '2rem' }}>
                <h1 className="title-gradient">Data visualizer</h1>

                <nav style={{
                    display: 'flex',
                    justifyContent: 'center',
                    gap: '1rem',
                    marginTop: '2rem'
                }}>
                    {sources.map(source => (
                        <button
                            key={source.id}
                            onClick={() => onSourceChange(source.id)}
                            style={{
                                background: currentSource === source.id ? 'var(--accent-color)' : 'var(--glass-bg)',
                                color: currentSource === source.id ? '#0f172a' : 'var(--text-primary)',
                                border: currentSource === source.id ? 'none' : '1px solid var(--glass-border)',
                                padding: '0.75rem 1.5rem',
                                borderRadius: '12px',
                                fontWeight: '600',
                                transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                                boxShadow: currentSource === source.id ? '0 0 20px var(--accent-glow)' : 'none'
                            }}
                        >
                            {source.label}
                        </button>
                    ))}
                </nav>
            </header>

            <main>
                {children}
            </main>
        </div>
    );
};

export default Layout;
