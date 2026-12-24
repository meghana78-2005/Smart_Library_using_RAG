/**
 * API Service for JNTUK R23 Smart Library Frontend
 * Communicates strictly with the FastAPI backend REST API.
 */

const API_BASE = import.meta.env.VITE_API_BASE_URL !== undefined
  ? import.meta.env.VITE_API_BASE_URL
  : 'http://127.0.0.1:8000';

async function handleResponse(response) {
  if (!response.ok) {
    let errorDetail = `Request failed with status ${response.status}`;
    try {
      const errJson = await response.json();
      if (errJson.detail) {
        errorDetail = typeof errJson.detail === 'string' ? errJson.detail : JSON.stringify(errJson.detail);
      }
    } catch {
      // ignore json parse error
    }
    throw new Error(errorDetail);
  }
  return response.json();
}

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/api/health`);
  return handleResponse(res);
}

export async function fetchFilters() {
  const res = await fetch(`${API_BASE}/api/metadata/filters`);
  return handleResponse(res);
}

export async function searchBooks({ query, top_k = 6, branch, semester, book_role }) {
  const res = await fetch(`${API_BASE}/api/search/semantic`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      query: query || '',
      top_k: Number(top_k),
      branch: branch || null,
      semester: semester || null,
      book_role: book_role || null
    })
  });
  return handleResponse(res);
}

export async function fetchBookDetails(bookId) {
  const res = await fetch(`${API_BASE}/api/books/${bookId}`);
  return handleResponse(res);
}

export async function fetchCourses({ branch, semester, academic_year, search } = {}) {
  const params = new URLSearchParams();
  if (branch) params.append('branch', branch);
  if (semester) params.append('semester', semester);
  if (academic_year) params.append('academic_year', academic_year);
  if (search) params.append('search', search);

  const url = `${API_BASE}/api/courses${params.toString() ? `?${params.toString()}` : ''}`;
  const res = await fetch(url);
  return handleResponse(res);
}

export async function fetchCourseBooks(courseId) {
  const res = await fetch(`${API_BASE}/api/courses/${courseId}/books`);
  return handleResponse(res);
}

export async function sendChatMessage({ question, top_k = 4, branch, semester, book_role }) {
  const res = await fetch(`${API_BASE}/api/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      question: question || '',
      top_k: Number(top_k),
      branch: branch || null,
      semester: semester || null,
      book_role: book_role || null
    })
  });
  return handleResponse(res);
}
