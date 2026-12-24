import React from 'react';
import { Search, Filter, X, Sparkles, MapPin, BookOpen, AlertCircle, RefreshCw } from 'lucide-react';
import { getCleanBranchOptions } from '../utils/formatters';

const SUGGESTIONS = [
  "books for learning Python programming",
  "machine learning textbooks for second year",
  "operating systems Silberschatz",
  "data structures and algorithms in C",
  "fluid mechanics and hydraulics"
];

export default function SearchPage({
  searchQuery,
  setSearchQuery,
  filters,
  setFilters,
  filterOptions,
  searchResults,
  loading,
  error,
  onSearch,
  onSelectBook,
  onClearFilters
}) {
  const selectedRole = filters.book_role || '';
  const branchOptions = getCleanBranchOptions(filterOptions.branches);

  const handleSubmit = (e) => {
    e.preventDefault();
    onSearch();
  };

  const handleSuggestionClick = (text) => {
    setSearchQuery(text);
    onSearch(text);
  };

  const handleFilterChange = (field, value) => {
    const nextFilters = { ...filters, [field]: value };
    setFilters(nextFilters);
    onSearch(undefined, nextFilters);
  };

  const handleRoleChange = (role) => {
    handleFilterChange('book_role', role);
  };

  return (
    <div className="search-page-container">
      {/* Hero Search Section */}
      <section className="search-hero">
        <div className="hero-text">
          <h2>Semantic Catalog Search</h2>
          <p>
            Search JNTUK R23 prescribed textbooks and reference books using natural language.
            Our Sentence Transformers vector engine finds relevant academic literature by meaning and context.
          </p>
        </div>

        <form className="search-bar-form" onSubmit={handleSubmit}>
          <div className="search-input-wrapper">
            <Search className="search-icon" size={20} />
            <input
              type="text"
              className="search-input"
              placeholder="e.g., 'Find books for learning Python programming' or subject keywords..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              aria-label="Search books"
            />
            {searchQuery && (
              <button
                type="button"
                className="clear-input-btn"
                onClick={() => setSearchQuery('')}
                aria-label="Clear query"
              >
                <X size={16} />
              </button>
            )}
          </div>
          <button type="submit" className="search-submit-btn" disabled={loading}>
            {loading ? <RefreshCw size={18} className="spinner" /> : <Search size={18} />}
            <span>{loading ? 'Searching...' : 'Search'}</span>
          </button>
        </form>

        {/* Suggestion Chips */}
        <div className="suggestions-container">
          <span className="suggestions-label"><Sparkles size={14} /> Try asking:</span>
          <div className="suggestions-list">
            {SUGGESTIONS.map((s, idx) => (
              <button
                key={idx}
                type="button"
                className="suggestion-chip"
                onClick={() => handleSuggestionClick(s)}
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Filter Controls Bar */}
      <section className="filter-bar">
        <div className="filter-group">
          <label htmlFor="branch-select"><Filter size={14} /> Branch</label>
          <select
            id="branch-select"
            value={filters.branch}
            onChange={(e) => handleFilterChange('branch', e.target.value)}
          >
            <option value="">All Branches</option>
            {branchOptions.map((b) => (
              <option key={b.value} value={b.value}>{b.label}</option>
            ))}
          </select>
        </div>

        <div className="filter-group">
          <label htmlFor="semester-select">Semester</label>
          <select
            id="semester-select"
            value={filters.semester}
            onChange={(e) => handleFilterChange('semester', e.target.value)}
          >
            <option value="">All Semesters</option>
            {filterOptions.semesters.map((s) => (
              <option key={s} value={s}>Semester {s}</option>
            ))}
          </select>
        </div>

        <div className="filter-group">
          <label>Book Role</label>
          <div className="role-btn-group">
            <button
              type="button"
              className={`role-toggle-btn ${selectedRole === '' ? 'active' : ''}`}
              onClick={() => handleRoleChange('')}
            >
              All
            </button>
            <button
              type="button"
              className={`role-toggle-btn ${selectedRole === 'textbook' ? 'active' : ''}`}
              onClick={() => handleRoleChange('textbook')}
            >
              Textbooks
            </button>
            <button
              type="button"
              className={`role-toggle-btn ${selectedRole === 'reference_book' ? 'active' : ''}`}
              onClick={() => handleRoleChange('reference_book')}
            >
              References
            </button>
          </div>
        </div>

        {(filters.branch || filters.semester || filters.book_role) && (
          <button type="button" className="clear-filters-btn" onClick={onClearFilters}>
            <X size={14} />
            <span>Clear Filters</span>
          </button>
        )}
      </section>

      {/* Error Banner */}
      {error && (
        <div className="alert alert-error">
          <AlertCircle size={20} />
          <div>
            <strong>Search Error:</strong> {error}
          </div>
          <button className="retry-btn" onClick={() => onSearch()}>Retry</button>
        </div>
      )}

      {/* Results Content Area */}
      <section className="search-results-section">
        {loading ? (
          <div className="loading-state">
            <RefreshCw size={36} className="spinner" />
            <p>Searching JNTUK R23 catalog and curriculum mappings...</p>
          </div>
        ) : searchResults && searchResults.results && searchResults.results.length > 0 ? (
          <>
            <div className="results-header">
              <span className="results-count">
                Found <strong>{searchResults.total_results}</strong> books for "{searchResults.query}"
              </span>
              <span className="relevance-notice">
                *Relevance scores indicate vector similarity, not absolute guarantees.
              </span>
            </div>

            <div className="book-cards-grid">
              {searchResults.results.map((book) => {
                const relevancePct = Math.round(book.similarity_score * 100);
                return (
                  <article key={book.book_id} className="book-card" onClick={() => onSelectBook(book)}>
                    <div className="card-top-bar">
                      <span className="badge badge-system">{book.system_book_id}</span>
                      <span className="relevance-badge" title="Vector cosine similarity indicator">
                        Relevance: {relevancePct}%
                      </span>
                    </div>

                    <h3 className="card-title">{book.title}</h3>
                    <p className="card-author">by {book.author || 'Author not specified'}</p>

                    <div className="card-meta-row">
                      <span><strong>Publisher:</strong> {book.publisher || 'Not available'}</span>
                      {book.catalog_edition && book.catalog_edition !== 'Not available' && (
                        <span><strong>Edition:</strong> {book.catalog_edition}</span>
                      )}
                    </div>

                    {/* Prescribed Courses Preview */}
                    <div className="card-courses-preview">
                      <span className="preview-label">Prescribed for:</span>
                      <div className="preview-tags">
                        {book.curriculum_mappings && book.curriculum_mappings.slice(0, 2).map((m) => (
                          <span
                            key={m.source_row_id}
                            className={`course-pill ${m.book_role === 'textbook' ? 'textbook-pill' : 'ref-pill'}`}
                          >
                            {m.book_role === 'textbook' ? '📘 ' : '📗 '}
                            {m.course_title} ({m.semester})
                          </span>
                        ))}
                        {book.curriculum_mappings && book.curriculum_mappings.length > 2 && (
                          <span className="more-pill">+{book.curriculum_mappings.length - 2} more</span>
                        )}
                      </div>
                    </div>

                    {/* Simulated Location Pill */}
                    <div className="card-location-row">
                      <MapPin size={14} className="location-pin" />
                      <span className="location-text">
                        {book.simulated_locations?.[0]?.location_label || 'Location not recorded'}
                      </span>
                      <span className="sim-chip">Simulated</span>
                    </div>

                    <div className="card-actions">
                      <button type="button" className="card-detail-btn">
                        <span>View Details</span>
                        <BookOpen size={15} />
                      </button>
                    </div>
                  </article>
                );
              })}
            </div>
          </>
        ) : searchResults && searchResults.results && searchResults.results.length === 0 ? (
          <div className="empty-state">
            <BookOpen size={48} className="empty-icon" />
            <h3>No books found matching your criteria</h3>
            <p>
              We couldn't find any JNTUK R23 syllabus books for "{searchResults.query}".
              Try searching with broader engineering keywords or clearing your active filters.
            </p>
            <button className="reset-search-btn" onClick={onClearFilters}>
              Clear Filters & Reset
            </button>
          </div>
        ) : null}
      </section>
    </div>
  );
}
