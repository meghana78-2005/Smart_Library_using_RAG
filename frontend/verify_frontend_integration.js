/**
 * Automated Verification Script for Frontend REST API Integration
 * Simulates React frontend service requests against the FastAPI backend.
 */

const API_BASE = 'http://127.0.0.1:8000';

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

async function runVerification() {
  console.log('='.repeat(70));
  console.log('FRONTEND TO BACKEND INTEGRATION VERIFICATION SUITE');
  console.log(`Backend Target: ${API_BASE}`);
  console.log('='.repeat(70));

  let passed = 0;
  let total = 0;

  async function test(name, fn) {
    total++;
    try {
      await fn();
      console.log(`[PASSED] ${name}`);
      passed++;
    } catch (err) {
      console.error(`[FAILED] ${name}: ${err.message}`);
    }
  }

  // 1. Health check
  await test('Endpoint: GET /api/health', async () => {
    const res = await fetch(`${API_BASE}/api/health`);
    const data = await handleResponse(res);
    if (data.status !== 'ok') throw new Error(`Unexpected status: ${data.status}`);
    if (data.database.total_books !== 725) throw new Error(`Expected 725 books, got ${data.database.total_books}`);
    if (data.database.total_recommendations !== 884) throw new Error(`Expected 884 recommendations, got ${data.database.total_recommendations}`);
    if (data.database.total_courses !== 166) throw new Error(`Expected 166 courses, got ${data.database.total_courses}`);
    if (data.vector_store.total_vectors !== 725) throw new Error(`Expected 725 vectors, got ${data.vector_store.total_vectors}`);
  });

  // 2. Metadata filters
  await test('Endpoint: GET /api/metadata/filters', async () => {
    const res = await fetch(`${API_BASE}/api/metadata/filters`);
    const data = await handleResponse(res);
    if (!Array.isArray(data.branches) || data.branches.length === 0) throw new Error('Branches missing');
    if (!Array.isArray(data.semesters) || data.semesters.length === 0) throw new Error('Semesters missing');
    if (!Array.isArray(data.academic_years) || data.academic_years.length === 0) throw new Error('Academic years missing');
    if (!Array.isArray(data.book_roles) || data.book_roles.length !== 2) throw new Error('Book roles missing');
  });

  // 3. Semantic Search - Valid Query
  await test('Endpoint: POST /api/search/semantic (Normal Query)', async () => {
    const res = await fetch(`${API_BASE}/api/search/semantic`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        query: 'books for learning Python programming',
        top_k: 5
      })
    });
    const data = await handleResponse(res);
    if (!Array.isArray(data.results) || data.results.length === 0) throw new Error('No results returned');
    const first = data.results[0];
    if (!first.title || !first.system_book_id || first.similarity_score === undefined) {
      throw new Error('Result missing required fields');
    }
    if (!Array.isArray(first.curriculum_mappings)) throw new Error('Missing curriculum_mappings');
    if (!Array.isArray(first.simulated_locations)) throw new Error('Missing simulated_locations');
  });

  // 4. Semantic Search - Filtered Query
  await test('Endpoint: POST /api/search/semantic (Filtered by Branch & Role)', async () => {
    const res = await fetch(`${API_BASE}/api/search/semantic`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        query: 'data structures',
        top_k: 3,
        branch: 'CSE',
        book_role: 'textbook'
      })
    });
    const data = await handleResponse(res);
    if (!Array.isArray(data.results)) throw new Error('Expected results array');
    for (const b of data.results) {
      const hasTextbook = b.curriculum_mappings.some(m => m.book_role === 'textbook');
      if (!hasTextbook) throw new Error(`Book ${b.system_book_id} did not match book_role filter`);
    }
  });

  // 5. Semantic Search - Out of Domain (Empty / low score handling)
  await test('Endpoint: POST /api/search/semantic (Out of Domain handling)', async () => {
    const res = await fetch(`${API_BASE}/api/search/semantic`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        query: 'how to bake chocolate cookies',
        top_k: 3
      })
    });
    const data = await handleResponse(res);
    if (!Array.isArray(data.results)) throw new Error('Results must be an array');
    // Scores should be low
    if (data.results.length > 0 && data.results[0].similarity_score > 0.5) {
      throw new Error(`Irrelevant query had unexpectedly high score: ${data.results[0].similarity_score}`);
    }
  });

  // 6. Book Details - Valid ID
  await test('Endpoint: GET /api/books/{book_id} (Valid Book)', async () => {
    const res = await fetch(`${API_BASE}/api/books/1`);
    const data = await handleResponse(res);
    if (data.book_id !== 1) throw new Error(`Expected book_id 1, got ${data.book_id}`);
    if (!data.system_book_id.startsWith('LIB-BK-')) throw new Error(`Invalid system_book_id: ${data.system_book_id}`);
    if (!Array.isArray(data.curriculum_mappings) || data.curriculum_mappings.length === 0) {
      throw new Error('Curriculum mappings empty');
    }
    const mapping = data.curriculum_mappings[0];
    if (mapping.source_row_id === undefined || !mapping.course_title) {
      throw new Error('Mapping missing provenance fields');
    }
  });

  // 7. Book Details - Missing Metadata (NULL preservation)
  await test('Endpoint: GET /api/books/{book_id} (NULL Metadata Handling)', async () => {
    // Book 526 has NULL or specific metadata in source
    const res = await fetch(`${API_BASE}/api/books/526`);
    const data = await handleResponse(res);
    if (!data.book_id) throw new Error('Book not found');
    // Verify properties exist without throwing undefined errors
    const _author = data.author || 'Author not specified';
    const _pub = data.publisher || 'Not available';
    const _isbn = data.isbn || 'Not available';
    if (typeof _author !== 'string' || typeof _pub !== 'string' || typeof _isbn !== 'string') {
      throw new Error('Metadata formatting failed');
    }
  });

  // 8. Book Details - Non-existent ID (Error Handling)
  await test('Endpoint: GET /api/books/{book_id} (404 Error Handling)', async () => {
    try {
      const res = await fetch(`${API_BASE}/api/books/99999`);
      await handleResponse(res);
      throw new Error('Expected 404 error but request succeeded');
    } catch (err) {
      if (!err.message.includes('404') && !err.message.includes('not found')) {
        throw new Error(`Expected not found error, got: ${err.message}`);
      }
    }
  });

  // 9. Courses List - Query & Filter
  await test('Endpoint: GET /api/courses', async () => {
    const res = await fetch(`${API_BASE}/api/courses?branch=CSE&semester=2-2`);
    const data = await handleResponse(res);
    if (!Array.isArray(data.courses) || data.courses.length === 0) {
      throw new Error('Courses list empty for CSE 2-2');
    }
    const course = data.courses[0];
    if (!course.course_title || course.textbooks_count === undefined || course.reference_books_count === undefined) {
      throw new Error('Course summary missing required count fields');
    }
  });

  // 10. Course Prescribed Books
  await test('Endpoint: GET /api/courses/{course_id}/books', async () => {
    const res = await fetch(`${API_BASE}/api/courses/1/books`);
    const data = await handleResponse(res);
    if (!Array.isArray(data.textbooks)) throw new Error('Missing textbooks array');
    if (!Array.isArray(data.reference_books)) throw new Error('Missing reference_books array');
    if (data.total_books !== (data.textbooks.length + data.reference_books.length)) {
      throw new Error('Mismatch between total_books and categorized counts');
    }
  });

  // 11. RAG Chat Assistant
  await test('Endpoint: POST /api/chat (Conversational Query)', async () => {
    const res = await fetch(`${API_BASE}/api/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        question: 'Which books can help me learn Python programming?',
        top_k: 3
      })
    });
    const data = await handleResponse(res);
    if (!data.answer || typeof data.answer !== 'string') throw new Error('Missing answer string');
    if (data.has_evidence !== true) throw new Error('Expected has_evidence to be true');
    if (!Array.isArray(data.recommended_books) || data.recommended_books.length === 0) {
      throw new Error('Recommended books empty');
    }
    if (!Array.isArray(data.citations) || data.citations.length === 0) {
      throw new Error('Citations empty');
    }
    if (!data.disclaimers || !data.disclaimers.syllabus_advisory || !data.disclaimers.simulated_location_advisory) {
      throw new Error('Disclaimers missing from chat response');
    }
  });

  console.log('='.repeat(70));
  console.log(`VERIFICATION SUMMARY: ${passed}/${total} TESTS PASSED`);
  console.log('='.repeat(70));

  if (passed !== total) {
    process.exit(1);
  }
}

runVerification().catch(err => {
  console.error('Fatal verification error:', err);
  process.exit(1);
});
