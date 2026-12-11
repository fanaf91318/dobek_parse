import React from 'react';

const DataCard = ({ item }) => {
    const formatDate = (dateString) => {
        try {
            return new Date(dateString).toLocaleString('uz-UZ', {
                year: 'numeric',
                month: 'long',
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            });
        } catch (e) {
            return dateString;
        }
    };

    return (
        <div style={{
            background: 'var(--glass-bg)',
            backdropFilter: 'blur(10px)',
            border: '1px solid var(--glass-border)',
            borderRadius: '16px',
            padding: '1.5rem',
            marginBottom: '1rem',
            boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
            transition: 'transform 0.2s ease',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.5rem'
        }}
            onMouseEnter={(e) => e.currentTarget.style.transform = 'translateY(-2px)'}
            onMouseLeave={(e) => e.currentTarget.style.transform = 'translateY(0)'}
        >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                <span style={{
                    fontSize: '0.75rem',
                    fontWeight: '600',
                    color: 'var(--accent-color)',
                    background: 'rgba(56, 189, 248, 0.1)',
                    padding: '0.25rem 0.75rem',
                    borderRadius: '999px',
                    border: '1px solid rgba(56, 189, 248, 0.2)'
                }}>
                    ID: {item.id}
                </span>
                <span style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                    {item.publish_date}
                </span>
            </div>

            <p style={{
                lineHeight: '1.6',
                color: 'var(--text-primary)',
                fontSize: '1rem',
                margin: '0.5rem 0 1rem 0',
                display: '-webkit-box',
                WebkitLineClamp: '4',
                WebkitBoxOrient: 'vertical',
                overflow: 'hidden'
            }}>
                {item.content}
            </p>

            <a
                href={item.url}
                target="_blank"
                rel="noopener noreferrer"
                style={{
                    alignSelf: 'flex-start',
                    fontSize: '0.875rem',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.25rem'
                }}
            >
                Read full article <span>&rarr;</span>
            </a>
        </div>
    );
};

export default DataCard;
