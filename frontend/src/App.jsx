import React, { useState, useEffect } from 'react';
import Layout from './components/Layout';
import DataCard from './components/DataCard';
import Pagination from './components/Pagination';
import { fetchData } from './services/api';

function App() {
  const [source, setSource] = useState('soliq_uz_data');
  const [data, setData] = useState([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const ITEMS_PER_PAGE = 20;

  useEffect(() => {
    const loadData = async () => {
      setLoading(true);
      setError(null);
      try {
        const result = await fetchData(source, page, ITEMS_PER_PAGE);
        // API returns { data: [...], pagination: { total_items: ..., ... } }
        if (result && result.data) {
          setData(result.data);
          if (result.pagination && result.pagination.total_items) {
            setTotalPages(Math.ceil(result.pagination.total_items / ITEMS_PER_PAGE));
          } else {
            setTotalPages(1);
          }
        } else {
          setData([]);
          setTotalPages(1);
        }
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    loadData();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, [source, page]);

  const handleSourceChange = (newSource) => {
    if (newSource !== source) {
      setSource(newSource);
      setPage(1);
    }
  };

  const handleNext = () => {
    setPage(p => p + 1);
  };

  const handlePrev = () => {
    setPage(p => Math.max(1, p - 1));
  };

  return (
    <Layout currentSource={source} onSourceChange={handleSourceChange}>
      {error && (
        <div style={{ color: '#ef4444', textAlign: 'center', margin: '2rem' }}>
          Error: {error}
        </div>
      )}

      {loading ? (
        <div style={{
          display: 'flex',
          justifyContent: 'center',
          margin: '4rem 0',
          color: 'var(--accent-color)'
        }}>
          <div className="loader" style={{
            width: '48px',
            height: '48px',
            border: '5px solid var(--glass-border)',
            borderBottomColor: 'var(--accent-color)',
            borderRadius: '50%',
            animation: 'spin 1s linear infinite'
          }} />
          <style>{`
            @keyframes spin {
              0% { transform: rotate(0deg); }
              100% { transform: rotate(360deg); }
            }
          `}</style>
        </div>
      ) : (
        <>
          <div style={{ animation: 'fadeIn 0.5s ease' }}>
            {data.length > 0 ? (
              data.map(item => (
                <DataCard key={item.id} item={item} />
              ))
            ) : (
              <div style={{ textAlign: 'center', color: 'var(--text-secondary)', marginTop: '2rem' }}>
                No data found.
              </div>
            )}
            <style>{`
            @keyframes fadeIn {
              from { opacity: 0; transform: translateY(10px); }
              to { opacity: 1; transform: translateY(0); }
            }
          `}</style>
          </div>

          <Pagination
            currentPage={page}
            totalPages={totalPages}
            onPageChange={setPage}
          />
        </>
      )}
    </Layout>
  );
}

export default App;
