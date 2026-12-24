import React, { useState, useEffect } from 'react';
import { GraduationCap, BookCheck, ExternalLink, ChevronDown, ChevronUp, Search, RefreshCw, AlertCircle, MapPin } from 'lucide-react';
import { fetchCourses, fetchCourseBooks } from '../services/api';
import { getCleanBranchOptions, getSourceStatusMeta } from '../utils/formatters';

export default function CourseExplorer({ filterOptions, onSelectBook }) {
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Filters
  const [branch, setBranch] = useState('');
  const [semester, setSemester] = useState('');
  const [academicYear, setAcademicYear] = useState('');
  const [searchTitle, setSearchTitle] = useState('');

  // Selected expanded course
  const [expandedCourseId, setExpandedCourseId] = useState(null);
  const [courseBooksData, setCourseBooksData] = useState({});
  const [courseBooksError, setCourseBooksError] = useState({});
  const [loadingBooks, setLoadingBooks] = useState(false);
  const branchOptions = getCleanBranchOptions(filterOptions.branches);

  const fetchCourseData = async (overrides) => {
    setLoading(true);
    setError(null);
    try {
      const b = overrides?.branch !== undefined ? overrides.branch : branch;
      const s = overrides?.semester !== undefined ? overrides.semester : semester;
      const y = overrides?.academicYear !== undefined ? overrides.academicYear : academicYear;
      const q = overrides?.searchTitle !== undefined ? overrides.searchTitle : searchTitle;

      const data = await fetchCourses({
        branch: b || undefined,
        semester: s || undefined,
        academic_year: y ? Number(y) : undefined,
        search: q || undefined
      });
      setCourses(data.courses || []);
    } catch (err) {
      setError(err.message || 'Failed to load courses.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let isSubscribed = true;
    const timer = setTimeout(async () => {
      setLoading(true);
      setError(null);
      try {
        const data = await fetchCourses({
          branch: branch || undefined,
          semester: semester || undefined,
          academic_year: academicYear ? Number(academicYear) : undefined,
          search: searchTitle || undefined
        });
        if (isSubscribed) {
          setCourses(data.courses || []);
        }
      } catch (err) {
        if (isSubscribed) {
          setError(err.message || 'Failed to load courses.');
        }
      } finally {
        if (isSubscribed) {
          setLoading(false);
        }
      }
    }, 180);

    return () => {
      isSubscribed = false;
      clearTimeout(timer);
    };
  }, [branch, semester, academicYear, searchTitle]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    fetchCourseData();
  };

  const handleToggleCourse = async (courseId) => {
    if (expandedCourseId === courseId) {
      setExpandedCourseId(null);
      return;
    }

    setExpandedCourseId(courseId);

    if (!courseBooksData[courseId]) {
      setLoadingBooks(true);
      setCourseBooksError(prev => ({ ...prev, [courseId]: null }));
      try {
        const data = await fetchCourseBooks(courseId);
        setCourseBooksData(prev => ({ ...prev, [courseId]: data }));
      } catch (err) {
        setCourseBooksError(prev => ({
          ...prev,
          [courseId]: err.message || 'Failed to load prescribed books for this course.'
        }));
      } finally {
        setLoadingBooks(false);
      }
    }
  };

  return (
    <div className="course-explorer-container">
      {/* Header */}
      <section className="explorer-header">
        <div className="header-icon-box">
          <GraduationCap size={28} />
        </div>
        <div>
          <h2>JNTUK R23 Curriculum Course Explorer</h2>
          <p>
            Browse cataloged course offerings and prescribed literature across engineering branches and semesters.
            Directly view assigned textbooks and reference books cited in syllabus documents.
          </p>
        </div>
      </section>

      {/* Filter Controls */}
      <section className="explorer-filters-bar">
        <form onSubmit={handleSearchSubmit} className="course-search-form">
          <div className="search-input-wrapper">
            <Search size={18} className="search-icon" />
            <input
              type="text"
              placeholder="Search course title (e.g., 'Data Structures', 'Operating Systems')..."
              value={searchTitle}
              onChange={(e) => setSearchTitle(e.target.value)}
            />
          </div>
          <button type="submit" className="course-search-btn">Filter</button>
        </form>

        <div className="dropdown-filters-row">
          <div className="filter-select-item">
            <label>Branch</label>
            <select value={branch} onChange={(e) => setBranch(e.target.value)}>
              <option value="">All Branches</option>
              {branchOptions.map((b) => (
                <option key={b.value} value={b.value}>{b.label}</option>
              ))}
            </select>
          </div>

          <div className="filter-select-item">
            <label>Semester</label>
            <select value={semester} onChange={(e) => setSemester(e.target.value)}>
              <option value="">All Semesters</option>
              {filterOptions.semesters.map((s) => (
                <option key={s} value={s}>Semester {s}</option>
              ))}
            </select>
          </div>

          <div className="filter-select-item">
            <label>Academic Year</label>
            <select value={academicYear} onChange={(e) => setAcademicYear(e.target.value)}>
              <option value="">All Years</option>
              <option value="1">Year 1</option>
              <option value="2">Year 2</option>
              <option value="3">Year 3</option>
              <option value="4">Year 4</option>
            </select>
          </div>

          {(branch || semester || academicYear || searchTitle) && (
            <button
              type="button"
              className="clear-filters-link"
              onClick={() => {
                setBranch('');
                setSemester('');
                setAcademicYear('');
                setSearchTitle('');
                fetchCourseData({ branch: '', semester: '', academicYear: '', searchTitle: '' });
              }}
            >
              Reset Filters
            </button>
          )}
        </div>
      </section>

      {/* Error state */}
      {error && (
        <div className="alert alert-error">
          <AlertCircle size={18} />
          <span>{error}</span>
          <button onClick={() => fetchCourseData()} className="retry-btn">Retry</button>
        </div>
      )}

      {/* Courses Accordion List */}
      <section className="courses-list-section">
        {loading ? (
          <div className="loading-state">
            <RefreshCw size={32} className="spinner" />
            <p>Loading course directory...</p>
          </div>
        ) : courses.length === 0 ? (
          <div className="empty-state">
            <GraduationCap size={44} className="empty-icon" />
            <h3>No courses match your filter selection</h3>
            <p>Try clearing filters or searching for another engineering subject.</p>
          </div>
        ) : (
          <div className="courses-accordion">
            <div className="courses-count-bar">
              Showing <strong>{courses.length}</strong> academic courses
            </div>

            {courses.map((c) => {
              const isExpanded = expandedCourseId === c.course_id;
              const details = courseBooksData[c.course_id];

              return (
                <div key={c.course_id} className={`course-card ${isExpanded ? 'expanded' : ''}`}>
                  <div className="course-card-header" onClick={() => handleToggleCourse(c.course_id)}>
                    <div className="course-info-col">
                      <div className="course-tags">
                        <span className="badge badge-reg">{c.regulation}</span>
                        <span className="badge badge-sem">Sem {c.semester}</span>
                        <span className="badge badge-branch">{c.branch_codes}</span>
                        {c.branch_aliases && (
                          <span className="alias-note">({c.branch_aliases})</span>
                        )}
                      </div>
                      <h3 className="course-title">{c.course_title}</h3>
                    </div>

                    <div className="course-meta-col">
                      <div className="counts-badges">
                        <span className="count-pill textbook">
                          📘 {c.textbooks_count} Textbooks
                        </span>
                        <span className="count-pill reference">
                          📗 {c.reference_books_count} References
                        </span>
                      </div>
                      <button className="toggle-btn" aria-label="Toggle course syllabus books">
                        {isExpanded ? <ChevronUp size={20} /> : <ChevronDown size={20} />}
                      </button>
                    </div>
                  </div>

                  {/* Expanded Content: Prescribed Books */}
                  {isExpanded && (
                    <div className="course-expanded-content">
                      {loadingBooks && !details ? (
                        <div className="loading-books">
                          <RefreshCw size={24} className="spinner" />
                          <span>Loading prescribed textbooks and reference books...</span>
                        </div>
                      ) : courseBooksError[c.course_id] ? (
                        <div className="alert alert-error">
                          <AlertCircle size={18} />
                          <span>{courseBooksError[c.course_id]}</span>
                        </div>
                      ) : details ? (
                        <div className="course-books-container">
                          {/* Textbooks Section */}
                          <div className="books-category-block">
                            <h4 className="category-title textbook-title">
                              <BookCheck size={18} />
                              Prescribed Textbooks ({details.textbooks?.length || 0})
                            </h4>
                            {details.textbooks && details.textbooks.length > 0 ? (
                              <div className="syllabus-books-grid">
                                {details.textbooks.map((b) => (
                                  <div key={b.source_row_id} className="syllabus-book-item" onClick={() => onSelectBook(b)}>
                                    <div className="item-header">
                                      <span className="badge badge-system">{b.system_book_id}</span>
                                      <span className="source-row-tag">Row #{b.source_row_id}</span>
                                    </div>
                                    <h5 className="item-title">{b.title}</h5>
                                    <p className="item-author">by {b.author || 'Author not specified'}</p>
                                    <p className="item-pub">Publisher: {b.publisher || 'Not available'}</p>
                                    
                                    <div className="item-location">
                                      <MapPin size={13} />
                                      <span>{b.simulated_rack} / {b.simulated_shelf}</span>
                                      <span className="sim-chip">Simulated</span>
                                    </div>

                                    {b.source_url && (() => {
                                      const srcMeta = getSourceStatusMeta(b.source_status);
                                      return (
                                        <a
                                          href={b.source_url}
                                          target="_blank"
                                          rel="noopener noreferrer"
                                          className={`pdf-link source-link-${srcMeta.tone}`}
                                          title={srcMeta.label}
                                          onClick={(e) => e.stopPropagation()}
                                        >
                                          <span>{srcMeta.shortLabel} (p. {b.source_page || 'N/A'})</span>
                                          <ExternalLink size={12} />
                                        </a>
                                      );
                                    })()}
                                  </div>
                                ))}
                              </div>
                            ) : (
                              <p className="text-muted">No textbooks specified in this syllabus copy.</p>
                            )}
                          </div>

                          {/* Reference Books Section */}
                          <div className="books-category-block">
                            <h4 className="category-title ref-title">
                              <BookCheck size={18} />
                              Prescribed Reference Books ({details.reference_books?.length || 0})
                            </h4>
                            {details.reference_books && details.reference_books.length > 0 ? (
                              <div className="syllabus-books-grid">
                                {details.reference_books.map((b) => (
                                  <div key={b.source_row_id} className="syllabus-book-item" onClick={() => onSelectBook(b)}>
                                    <div className="item-header">
                                      <span className="badge badge-system">{b.system_book_id}</span>
                                      <span className="source-row-tag">Row #{b.source_row_id}</span>
                                    </div>
                                    <h5 className="item-title">{b.title}</h5>
                                    <p className="item-author">by {b.author || 'Author not specified'}</p>
                                    <p className="item-pub">Publisher: {b.publisher || 'Not available'}</p>
                                    
                                    <div className="item-location">
                                      <MapPin size={13} />
                                      <span>{b.simulated_rack} / {b.simulated_shelf}</span>
                                      <span className="sim-chip">Simulated</span>
                                    </div>

                                    {b.source_url && (() => {
                                      const srcMeta = getSourceStatusMeta(b.source_status);
                                      return (
                                        <a
                                          href={b.source_url}
                                          target="_blank"
                                          rel="noopener noreferrer"
                                          className={`pdf-link source-link-${srcMeta.tone}`}
                                          title={srcMeta.label}
                                          onClick={(e) => e.stopPropagation()}
                                        >
                                          <span>{srcMeta.shortLabel} (p. {b.source_page || 'N/A'})</span>
                                          <ExternalLink size={12} />
                                        </a>
                                      );
                                    })()}
                                  </div>
                                ))}
                              </div>
                            ) : (
                              <p className="text-muted">No reference books specified in this syllabus copy.</p>
                            )}
                          </div>
                        </div>
                      ) : null}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </section>
    </div>
  );
}
