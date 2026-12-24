import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import SearchPage from './components/SearchPage';
import CourseExplorer from './components/CourseExplorer';
import ChatAssistant from './components/ChatAssistant';
import BookDetailModal from './components/BookDetailModal';
import { fetchHealth, fetchFilters, searchBooks, fetchBookDetails } from './services/api';

export default function App() {
  const [activeTab, setActiveTab] = useState('search');
  const [health, setHealth] = useState(null);
  const [healthError, setHealthError] = useState(false);
  const [filterOptions, setFilterOptions] = useState({ branches: [], semesters: [], academic_years: [], book_roles: [] });

  // Search state
  const [searchQuery, setSearchQuery] = useState('');
  const [filters, setFilters] = useState({ branch: '', semester: '', book_role: '' });
  const [searchResults, setSearchResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Selected book for details modal
  const [selectedBook, setSelectedBook] = useState(null);

  const executeSearch = async (overrideQuery, filterOverrides) => {
    const activeFilters = filterOverrides !== undefined ? filterOverrides : filters;
    const q = (overrideQuery !== undefined ? overrideQuery : searchQuery).trim();
    setLoading(true);
    setError(null);

    try {
      const data = await searchBooks({
        query: q || "engineering computer science",
        top_k: 12,
        branch: activeFilters.branch || undefined,
        semester: activeFilters.semester || undefined,
        book_role: activeFilters.book_role || undefined
      });
      setSearchResults(data);
    } catch (err) {
      setError(err.message || 'Failed to execute search. Ensure backend server is running on port 8000.');
    } finally {
      setLoading(false);
    }
  };

  // Initial load
  useEffect(() => {
    async function init() {
      try {
        const h = await fetchHealth();
        setHealth(h);
        setHealthError(false);
      } catch (err) {
        console.warn('Backend health check failed:', err);
        setHealthError(true);
      }

      try {
        const f = await fetchFilters();
        if (f) setFilterOptions(f);
      } catch (err) {
        console.warn('Failed to load filter options:', err);
      }

      // Initial catalog search
      setLoading(true);
      try {
        const data = await searchBooks({
          query: "engineering mathematics and programming",
          top_k: 12
        });
        setSearchResults(data);
      } catch (err) {
        setError(err.message || 'Failed to execute initial catalog search.');
      } finally {
        setLoading(false);
      }
    }
    init();
  }, []);

  const handleClearFilters = () => {
    const emptyFilters = { branch: '', semester: '', book_role: '' };
    setFilters(emptyFilters);
    executeSearch(undefined, emptyFilters);
  };

  const handleOpenBookModal = async (book) => {
    try {
      // Fetch fresh, full book details by ID
      const full = await fetchBookDetails(book.book_id);
      setSelectedBook(full);
    } catch {
      // Fallback to currently available book object if fetch fails
      setSelectedBook(book);
    }
  };

  return (
    <div className="app-layout">
      <Navbar activeTab={activeTab} setActiveTab={setActiveTab} health={health} healthError={healthError} />

      <main className="main-content">
        {activeTab === 'search' && (
          <SearchPage
            searchQuery={searchQuery}
            setSearchQuery={setSearchQuery}
            filters={filters}
            setFilters={setFilters}
            filterOptions={filterOptions}
            searchResults={searchResults}
            loading={loading}
            error={error}
            onSearch={executeSearch}
            onSelectBook={handleOpenBookModal}
            onClearFilters={handleClearFilters}
          />
        )}

        {activeTab === 'courses' && (
          <CourseExplorer
            filterOptions={filterOptions}
            onSelectBook={handleOpenBookModal}
          />
        )}

        {activeTab === 'chat' && (
          <ChatAssistant
            onSelectBook={handleOpenBookModal}
            health={health}
            filterOptions={filterOptions}
          />
        )}
      </main>

      {selectedBook && (
        <BookDetailModal
          book={selectedBook}
          onClose={() => setSelectedBook(null)}
        />
      )}
    </div>
  );
}
